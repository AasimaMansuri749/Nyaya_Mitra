"""Step 3a - clean raw extracted text and turn it into paragraphs.

Raw PDF text is messy: headers/footers on every page, page numbers, browser print
stamps, amendment footnotes, and lines hard-wrapped in the middle of sentences.
Garbage in the index means garbage in the answers, so we fix that here.

clean_pages(raw_text, source_type) -> list of pages, each page a list of paragraphs.
"""
import re
from collections import Counter

# Whole lines that carry no meaning.
NOISE_LINE = re.compile(
    r"^(?:"
    r"\d{1,4}"                                    # bare page number
    r"|page \d+(?: of \d+)?"                      # "Page 3 of 9"
    r"|\d{1,2}/\d{1,2}/\d{4},?\s+\d{1,2}:\d{2}.*" # browser print stamp "14/09/2026, 12:47"
    r"|https?://\S+"                              # URL-only line
    r"|about:blank.*"
    r"|=+|-{3,}|_{3,}"                            # ascii rules
    r"|SECTION \d+[A-Z]{0,2}"                     # banner lines in the curated IT Act file
    r")$",
    re.IGNORECASE,
)

# Statute amendment footnotes, e.g. "1. Subs. by Act 10 of 2009, s. 4 (w.e.f. 27-10-2009)."
FOOTNOTE = re.compile(
    r"^\d{1,3}\.\s+(?:Subs\.|Ins\.|Omitted|Rep\.|Added|Re-?numbered|The (?:words?|figures?|brackets?|letters?)\b|"
    r"Clause|Sub-sections?|Proviso|See\b|Vide\b).*",
    re.IGNORECASE,
)

# A line that starts a new paragraph/list item rather than continuing the previous line.
NEW_ITEM = re.compile(
    r"^(?:\(\w{1,5}\)|\d{1,3}[A-Z]{0,2}\.\s|[ivx]{1,5}\.\s|[•▪●]\s|[-–]\s|#{1,6}\s|Table\s|Illustrations?\b|Explanation\b|CHAPTER\b)"
)


def _looks_like_heading(line):
    """Short, capitalised, no sentence punctuation: 'Limited Liability of a Customer'."""
    return (len(line) <= 80 and line[0].isupper()
            and not line.endswith((".", ",", ";", ":", ")", "-", "–", "—")))


def _repeated_lines(pages):
    """Short lines that appear on many pages are running headers/footers."""
    if len(pages) < 6:
        return set()
    counts = Counter()
    for page in pages:
        counts.update({ln.strip() for ln in page.splitlines() if 3 <= len(ln.strip()) < 120})
    limit = max(4, int(len(pages) * 0.4))
    return {ln for ln, c in counts.items() if c >= limit}


def _paragraphs(lines):
    """Join hard-wrapped lines into paragraphs."""
    paras, cur = [], ""
    for line in lines:
        if not line:                              # blank line ends a paragraph
            if cur:
                paras.append(cur)
            cur = ""
            continue
        heading = _looks_like_heading(line) or line.startswith("#")
        if cur and (NEW_ITEM.match(line) or heading):
            paras.append(cur)
            cur = ""
        if not cur:
            cur = line
        elif cur.endswith("-") and line[:1].islower():     # de-hyphenate "regu-\nlation"
            cur = cur[:-1] + line
        else:
            cur += " " + line
        if heading:                               # a heading never swallows the next line
            paras.append(cur)
            cur = ""
    if cur:
        paras.append(cur)
    return [re.sub(r"\s+", " ", p).strip() for p in paras if p.strip()]


def clean_pages(raw, source_type=""):
    pages = raw.split("\f")
    repeated = _repeated_lines(pages)
    cleaned = []
    for page in pages:
        keep = []
        for ln in page.splitlines():
            s = ln.strip()
            if s and (NOISE_LINE.match(s) or s in repeated):
                continue
            if s and source_type == "statute" and FOOTNOTE.match(s):
                continue
            keep.append(s)
        cleaned.append(_paragraphs(keep))
    return cleaned
