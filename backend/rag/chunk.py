
"""Step 3b - split cleaned paragraphs into chunks and attach metadata.

A chunk is the unit we embed and retrieve (~1200 characters, ~300 tokens).
Rules that make retrieval good:
  * a chunk never crosses a section boundary (Section 318 text never mixes with 319)
  * neighbouring chunks of one section overlap a little, so a sentence cut at the edge
    is still whole in one of them
  * every chunk starts with a header line ("Title | Section 66D: ...") so the
    embedding "knows" where the text came from, and so we can cite it

    python -m rag.chunk bns_2023 --show 3          # inspect a document's chunks
    python -m rag.chunk bns_2023 --section 318
"""
import argparse
import re

from . import config
from .clean import clean_pages
from .manifest import MANIFEST

# "318. Cheating.—(1) Whoever ..."   or   "66D. Punishment for ... .–Whoever ..."
SECTION_RE = re.compile(r"^(\d{1,3}[A-Z]{0,2})\.\s+(.{3,160}?)\.\s?[—–-]")
MD_HEADING_RE = re.compile(r"^#{1,6}\s+(.*)")
# Chapter titles inside statutes ("CHAPTER XVII", "Of cheating") are not law text; they would
# otherwise be glued onto the end of the previous section as a junk chunk.
CHAPTER_HEADING_RE = re.compile(r"^(?:CHAPTER\s+[IVXLC]+\b.*|Of\s[\w ,\-’']{3,70})$")
SENTENCE_SPLIT = re.compile(r"(?<=[.;:?!])\s+(?=[A-Z(\d])")


def _tail_for_overlap(body):
    """Last ~CHUNK_OVERLAP characters, starting at a word boundary."""
    if len(body) <= config.CHUNK_OVERLAP:
        return body
    tail = body[-config.CHUNK_OVERLAP:]
    cut = tail.find(" ")
    return tail[cut + 1:] if cut != -1 else tail


def make_chunks(entry, pages):
    """pages: list (per page) of paragraph strings. Returns a list of chunk dicts."""
    is_statute = entry["source_type"] == "statute"
    atomic = entry["source_type"] == "synthetic"        # one row = one chunk
    keep = entry.get("keep_sections")

    chunks = []
    st = {"section": "", "title": "", "page": 1, "pieces": [], "new_len": 0, "n_in_section": 0}

    def header():
        parts = [entry["title"]]
        if st["section"]:
            parts.append(f"Section {st['section']}: {st['title']}")
        elif st["title"]:
            parts.append(st["title"])
        return " | ".join(parts)

    def emit(carry):
        body = "\n".join(st["pieces"]).strip()
        # drop crumbs, but never drop the first chunk of a section if it has real content
        min_len = 40 if st["n_in_section"] == 0 else config.MIN_CHUNK_CHARS
        if body and st["new_len"] >= min_len:
            chunks.append({
                "id": f"{entry['id']}:{len(chunks):05d}",
                "text": f"{header()}\n{body}",
                "metadata": {
                    "doc_id": entry["id"],
                    "doc_title": entry["title"],
                    "source_type": entry["source_type"],
                    "tier": entry["tier"],
                    "categories": ",".join(entry["categories"]),
                    "section": st["section"],
                    "section_title": st["title"],
                    "page": st["page"],
                },
            })
            st["n_in_section"] += 1
        st["pieces"] = [_tail_for_overlap(body)] if (carry and body) else []
        st["new_len"] = 0

    def add(piece, page):
        if not st["pieces"]:
            st["page"] = page
        if st["new_len"] and sum(map(len, st["pieces"])) + len(piece) > config.CHUNK_CHARS:
            emit(carry=True)
            st["page"] = page
        st["pieces"].append(piece)
        st["new_len"] += len(piece)

    def new_section(number, title):
        emit(carry=False)
        st.update(section=number, title=title, n_in_section=0)

    for page_no, paras in enumerate(pages, 1):
        for p in paras:
            if is_statute and CHAPTER_HEADING_RE.match(p):
                continue
            md = MD_HEADING_RE.match(p)
            sec = SECTION_RE.match(p) if is_statute else None
            if sec:
                new_section(sec.group(1), sec.group(2).strip())
            elif md:
                new_section("", re.sub(r"[*_`]", "", md.group(1)).strip())
                continue                                  # heading text lives in the header
            if keep is not None and st["section"] not in keep:
                continue                                  # statute section we don't want
            if atomic:
                emit(carry=False)
                add(p, page_no)
                emit(carry=False)
                continue
            if len(p) > config.CHUNK_CHARS:               # very long paragraph: split by sentence
                for s in SENTENCE_SPLIT.split(p):
                    add(s, page_no)
            else:
                add(p, page_no)
    emit(carry=False)
    return chunks


def chunk_entry(entry, raw_text):
    return make_chunks(entry, clean_pages(raw_text, entry["source_type"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("doc_id")
    ap.add_argument("--show", type=int, default=0, help="print the first N chunks")
    ap.add_argument("--section", help="print chunks of this section number")
    a = ap.parse_args()
    entry = next(m for m in MANIFEST if m["id"] == a.doc_id)
    raw = (config.EXTRACTED_DIR / f"{a.doc_id}.txt").read_text(encoding="utf-8")
    cs = chunk_entry(entry, raw)
    lens = [len(c["text"]) for c in cs]
    print(f"{a.doc_id}: {len(cs)} chunks, avg {sum(lens)//max(1,len(lens))} chars, max {max(lens, default=0)}")
    secs = sorted({c["metadata"]["section"] for c in cs if c["metadata"]["section"]},
                  key=lambda s: (int(re.match(r'\d+', s).group()), s))
    if secs:
        print("sections found:", ", ".join(secs[:60]), "..." if len(secs) > 60 else "")
    shown = [c for c in cs if a.section and c["metadata"]["section"] == a.section] if a.section else cs[:a.show]
    for c in shown:
        print("\n---", c["id"], c["metadata"]["page"], "---")
        print(c["text"][:900])
