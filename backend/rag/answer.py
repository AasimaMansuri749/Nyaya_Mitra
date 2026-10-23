"""The whole RAG pipeline: question in -> grounded, cited answer out.

    question -> rewrite into legal terms -> hybrid search -> prompt + local LLM -> safety checks -> answer

    from rag.answer import answer_question
    result = answer_question("someone took money from my UPI, what do I do?")
    result["answer"], result["steps"], result["citations"]

Modes in result["mode"]:
    "llm"             normal: the local model wrote the answer from retrieved sources
    "no_answer"       sources did not cover the question; we say so instead of guessing
    "retrieval_only"  the LLM is not running; we return the relevant provisions only
"""
import json
import re

from . import config, llm, prompts
from .retrieve import citation, search

HELPLINE = {"number": "1930", "portal": "cybercrime.gov.in",
            "text": "If money was lost, call 1930 immediately and report at cybercrime.gov.in."}
DISCLAIMER = "This is general legal information from our document library, not legal advice."

# Short names so citation badges stay readable.
ACT_SHORT = {"bns_2023": "BNS 2023", "it_act_extract": "IT Act 2000", "it_act_full": "IT Act 2000",
             "bnss_2023": "BNSS 2023", "bsa_2023": "BSA 2023", "pmla_2002": "PMLA 2002",
             "jan_vishwas_2023": "Jan Vishwas Act 2023"}
TYPE_LABEL = {"regulation": "RBI / Regulation", "case_law": "Case law", "procedure": "Procedure (SOP)",
              "govt_release": "Govt release", "case_study": "Case study", "research": "Research",
              "textbook": "Reference", "statute": "Statute",
              "synthetic": "Scam guide (not legal authority)"}


# ------------------------------------------------------------------ helpers
def _shorten(title, limit=56):
    """Cut a long title at a word boundary so badges stay readable."""
    if len(title) <= limit:
        return title
    return title[:limit].rsplit(" ", 1)[0].rstrip(" ,:(-") + "…"


def format_citation(hit):
    """Shape a retrieved chunk like the frontend's CitationBadge expects: {section, act, description}."""
    body = hit["text"].split("\n", 1)[-1].strip()
    if hit["source_type"] == "statute" and hit.get("section"):
        return {"section": f"Section {hit['section']}",
                "act": ACT_SHORT.get(hit["doc_id"], hit["doc_title"]),
                "description": hit.get("section_title") or body[:120], "doc_id": hit["doc_id"]}
    if hit["source_type"] == "case_law" and hit.get("section_title"):      # Q&A sets: label by case, not by dataset
        return {"section": _shorten(hit["section_title"], 70), "act": TYPE_LABEL["case_law"],
                "description": re.sub(r"\s+", " ", body)[:140] + "...", "doc_id": hit["doc_id"]}
    return {"section": f"{_shorten(hit['doc_title'])} (p.{hit['page']})",
            "act": TYPE_LABEL.get(hit["source_type"], hit["source_type"]),
            "description": re.sub(r"\s+", " ", body)[:140] + "...", "doc_id": hit["doc_id"]}


def _dedupe(citations):
    seen, out = set(), []
    for c in citations:
        key = (c["section"], c["act"])
        if key not in seen:
            seen.add(key)
            out.append(c)
    return out


def _parse_json(raw):
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        m = re.search(r"\{.*\}", raw or "", re.S)
        try:
            return json.loads(m.group()) if m else None
        except json.JSONDecodeError:
            return None


def _rewrite(question):
    """Ask the LLM for legal search terms. Returns "" on any failure (we then search with the original only)."""
    try:
        out = llm.chat(prompts.rewrite_messages(question), temperature=0.0, max_tokens=60, timeout=60)
        return out.strip().strip('"').splitlines()[0][:300]
    except Exception:
        return ""


SECTION_REF = re.compile(r"\bsection\s+(\d+[A-Z]{0,2})", re.I)


def _remove_unsupported_sections(text, allowed_context):
    """Drop any sentence that cites a 'Section N' that is NOT in the retrieved sources.
    Small models sometimes invent section numbers; for legal text that must never reach the user."""
    kept, dropped = [], 0
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        refs = SECTION_REF.findall(sentence)
        # The number must appear as "Section N" (chunk header / cross-reference) or start a line as "N." -
        # a bare number elsewhere (page number, amount, year) does not count as support.
        if all(re.search(rf"(?i:\bsections?\s+(?:[\w(),]+\s+)*?{re.escape(r)}(?![\w])|^{re.escape(r)}\.)",
                         allowed_context, re.M) for r in refs):
            kept.append(sentence)
        else:
            dropped += 1
    return " ".join(kept), dropped


def _merge(first, second, k):
    """Combine two ranked hit lists (Reciprocal Rank Fusion): a chunk found by both searches rises."""
    score, by_id = {}, {}
    for ranking in (first, second):
        for rank, h in enumerate(ranking, 1):
            score[h["id"]] = score.get(h["id"], 0) + 1.0 / (60 + rank)
            by_id.setdefault(h["id"], h)
    return [by_id[i] for i in sorted(score, key=score.get, reverse=True)[:k]]


def _base(mode, query, hits):
    return {"mode": mode, "answerable": False, "answer": "", "steps": [], "citations": [],
            "helpline": HELPLINE, "disclaimer": DISCLAIMER, "query_used": query, "warnings": [],
            "sources": [{"n": i, "citation": citation(h), "score": h["score"], "doc_id": h["doc_id"]}
                        for i, h in enumerate(hits, 1)]}


# ------------------------------------------------------------------ main entry
def answer_question(question, category=None, k=None, rewrite=None):
    question = question.strip()
    k = k or config.CONTEXT_K
    legal_query = _rewrite(question) if (config.REWRITE_QUERY if rewrite is None else rewrite) else ""
    # Search with the user's own words AND the legal-terms rewrite, then merge, so a bad rewrite cannot hurt.
    hits = search(question, k=k * 2, category=category)
    if legal_query:
        hits = _merge(hits, search(legal_query, k=k * 2, category=category), k)
    else:
        hits = hits[:k]
    query = f"{question}  ||  {legal_query}" if legal_query else question

    if not hits:
        res = _base("no_answer", query, hits)
        res["answer"] = ("I could not find anything about this in the legal documents I have, so I can't answer "
                         "reliably. " + HELPLINE["text"])
        return res

    context = prompts.build_context(hits, citation)
    try:
        raw = llm.chat(prompts.answer_messages(question, context), schema=prompts.ANSWER_SCHEMA)
    except llm.LLMUnavailable as e:
        res = _base("retrieval_only", query, hits)
        res.update(answer="The AI answer service is not running right now. Here are the most relevant provisions "
                          "from our legal documents:",
                   citations=_dedupe([format_citation(h) for h in hits[:4]]),
                   warnings=[str(e)])
        return res

    data = _parse_json(raw)
    if not data or not isinstance(data.get("answer"), str):
        res = _base("retrieval_only", query, hits)
        res.update(answer="I could not produce a reliable written answer. These are the most relevant provisions:",
                   citations=_dedupe([format_citation(h) for h in hits[:4]]),
                   warnings=["model returned unparseable output"])
        return res

    # --- safety checks on what the model wrote
    res = _base("llm", query, hits)
    allowed = " ".join(h["text"] for h in hits)
    answer, dropped = _remove_unsupported_sections(data["answer"], allowed)
    steps = []
    for s in data.get("steps") or []:
        s2, d = _remove_unsupported_sections(str(s), allowed)
        dropped += d
        if s2.strip():
            steps.append(s2.strip())
    if dropped:
        res["warnings"].append(f"removed {dropped} sentence(s) citing sections not found in the sources")

    answerable = bool(data.get("answerable")) and bool(answer.strip())
    if not answerable:
        res.update(mode="no_answer",
                   answer=("I could not find a reliable answer to this in the legal documents I have. "
                           + HELPLINE["text"] + " A lawyer or your District Legal Services Authority can advise on your specific case."))
        return res

    used = [n for n in data.get("used_sources", []) if isinstance(n, int) and 1 <= n <= len(hits)]
    chosen = [hits[n - 1] for n in used] or hits[:3]
    res.update(answerable=True, answer=answer.strip(), steps=steps[:5],
               citations=_dedupe([format_citation(h) for h in chosen]))
    return res
