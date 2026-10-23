"""The NyayMitra agent: a multi-step AI that understands the user's situation, decides what to look up,
reads the documents, applies the rules to THIS user's facts, and checks its own claims.

    from rag.agent import run_agent
    result = run_agent("I shared my OTP and lost Rs 50,000", history=[...previous chat messages...])

Steps (each is one short job, so even a small local model does it well):
    1 UNDERSTAND  model reads the chat, extracts the facts (shared OTP? how fast did they tell the bank?),
                  decides if the question is in scope, and writes its own search queries
    2 SEARCH      tool call: hybrid search of the legal documents, once per query, results merged
    3 COMPOSE     model writes the answer from the sources, applying the user's facts; every sentence and
                  step must name the source that supports it
    4 VERIFY      model fact-checks each claim against its source; unsupported claims are deleted
    5 FOLLOW-UP   if an important fact is missing (e.g. days before reporting) the agent asks for it

The result has the same shape as rag.answer.answer_question() plus "follow_up_question", "facts" and a
"trace" of what the agent did - handy for showing how it works.
"""
import time

from . import agent_prompts as P
from . import config, llm, prompts
from .answer import (DISCLAIMER, HELPLINE, _base, _dedupe, _parse_json, _remove_unsupported_sections,
                     format_citation)
from .guide import scenario_note
from .retrieve import citation, search

MAX_QUERIES = 3
REPORT_QUERY = "how to report cyber financial fraud helpline 1930 national cybercrime reporting portal"


def _fuse(rankings, k):
    """Reciprocal Rank Fusion over several ranked lists: a chunk found by many searches rises to the top."""
    score, by_id = {}, {}
    for ranking in rankings:
        for rank, h in enumerate(ranking, 1):
            score[h["id"]] = score.get(h["id"], 0) + 1.0 / (60 + rank)
            by_id.setdefault(h["id"], h)
    return [by_id[i] for i in sorted(score, key=score.get, reverse=True)[:k]]


def _clean_claims(items, n_sources):
    """Keep only well-formed {text, source} items whose source number really exists."""
    out = []
    for it in items or []:
        if isinstance(it, dict) and isinstance(it.get("text"), str) and it["text"].strip() \
                and isinstance(it.get("source"), int) and 1 <= it["source"] <= n_sources:
            out.append({"text": it["text"].strip(), "source": it["source"]})
    return out


def run_agent(question, category=None, history=None, on_event=None, verify=None):
    t0 = time.time()
    history = history or []
    trace = []

    def step(name, detail):
        trace.append({"step": name, "detail": detail, "seconds": round(time.time() - t0, 1)})
        if on_event:
            on_event(name, detail)

    question = question.strip()

    # ------------------------------------------------------------------ 1. UNDERSTAND
    step("understand", "Reading your situation")
    try:
        u = _parse_json(llm.chat(P.understand_messages(question, history), schema=P.UNDERSTAND_SCHEMA,
                                 max_tokens=380, timeout=120)) or {}
    except llm.LLMUnavailable as e:
        # No model available: still return the most relevant provisions rather than failing.
        hits = search(question, k=config.CONTEXT_K, category=category)
        res = _base("retrieval_only", question, hits)
        res.update(answer="The AI service is not running right now. Here are the most relevant provisions from our "
                          "legal documents:", citations=_dedupe([format_citation(h) for h in hits[:4]]),
                   warnings=[str(e)], follow_up_question="", facts={}, trace=trace)
        return res
    u.setdefault("in_scope", True)
    # What kind of fraud it is changes who bears the loss; tell the writing step (see guide.scenario_note).
    u["scenario_note"] = scenario_note(" ".join([m["text"] for m in history if m["role"] == "user"] + [question]))

    if not u["in_scope"]:
        step("decide", "This is outside banking, UPI and loan fraud")
        res = _base("no_answer", question, [])
        res.update(answer=("I can help with banking fraud, UPI fraud and loan fraud in India, and the related laws and "
                           "your rights. I can't help with this question. " + HELPLINE["text"]),
                   follow_up_question="", facts=u, trace=trace)
        return res
    step("understand", f"Situation: {u.get('situation', '')}")

    cat = category or (u.get("category") if u.get("category") != "other" else None)

    # ------------------------------------------------------------------ 2. SEARCH (tool use)
    queries = [q.strip() for q in u.get("search_queries", []) if isinstance(q, str) and q.strip()][:MAX_QUERIES]
    if u.get("money_lost") == "yes" and REPORT_QUERY not in queries:
        queries.append(REPORT_QUERY)
    all_queries = [question] + queries
    rankings = []
    for q in all_queries:
        step("search", f"Searching legal documents: “{q[:90]}”")
        rankings.append(search(q, k=4, category=cat))
    hits = _fuse(rankings, config.CONTEXT_K)
    step("search", f"Found {len(hits)} relevant passages")
    if not hits:
        res = _base("no_answer", question, [])
        res.update(answer="I could not find anything about this in the legal documents I have. " + HELPLINE["text"],
                   follow_up_question="", facts=u, trace=trace)
        return res

    # ------------------------------------------------------------------ 3. COMPOSE
    step("compose", "Writing the answer from the sources")
    context = prompts.build_context(hits, citation)
    try:
        data = _parse_json(llm.chat(P.compose_messages(question, P.facts_block(u), context),
                                    schema=P.COMPOSE_SCHEMA, max_tokens=800)) or {}
    except llm.LLMUnavailable as e:
        res = _base("retrieval_only", question, hits)
        res.update(answer="The AI service stopped responding. Here are the most relevant provisions:",
                   citations=_dedupe([format_citation(h) for h in hits[:4]]), warnings=[str(e)],
                   follow_up_question="", facts=u, trace=trace)
        return res

    points = _clean_claims(data.get("answer_points"), len(hits))
    steps_ = _clean_claims(data.get("steps"), len(hits))
    res = _base("llm", " | ".join(all_queries), hits)
    res["facts"], res["trace"] = u, trace

    # ------------------------------------------------------------------ 4. VERIFY
    claims = [dict(c, id=i, kind=k) for i, (k, c) in enumerate(
        [("point", p) for p in points] + [("step", s) for s in steps_], 1)]
    dropped = 0
    for c in claims:                                   # (a) a cited section number must exist in the CITED source
        text, d = _remove_unsupported_sections(c["text"], hits[c["source"] - 1]["text"])
        if d or not text.strip():
            c["drop"] = True
            dropped += 1
    do_verify = config.AGENT_VERIFY if verify is None else verify
    if do_verify and claims:
        step("verify", "Fact-checking each claim against its source")
        used = sorted({c["source"] for c in claims})
        sources_text = "\n\n".join(f"[{n}] {hits[n - 1]['text'].split(chr(10), 1)[-1][:config.CONTEXT_CHARS]}" for n in used)
        try:
            verdicts = (_parse_json(llm.chat(P.verify_messages(claims, sources_text), schema=P.VERIFY_SCHEMA,
                                             max_tokens=200 + 25 * len(claims))) or {}).get("verdicts", [])
            ok = {v["id"]: v["supported"] for v in verdicts if isinstance(v, dict) and "id" in v}
            if not ok:
                res["warnings"].append("claims could not be fact-checked")
            for c in claims:
                # With a working verifier, a claim it did not explicitly approve is not shown.
                if ok and ok.get(c["id"]) is not True and not c.get("drop"):
                    c["drop"] = True
                    dropped += 1
        except llm.LLMUnavailable:
            res["warnings"].append("claims could not be fact-checked")
    if dropped:
        res["warnings"].append(f"removed {dropped} claim(s) the sources did not support")
        step("verify", f"Removed {dropped} unsupported claim(s)")

    keep = [c for c in claims if not c.get("drop")]
    kept_points = [c for c in keep if c["kind"] == "point"]
    kept_steps = [c for c in keep if c["kind"] == "step"]

    # ------------------------------------------------------------------ 5. ASSEMBLE + FOLLOW-UP
    follow_up = (data.get("follow_up_question") or "").strip()
    if not follow_up and u.get("missing_info"):
        follow_up = str(u["missing_info"][0]).strip()
    res["follow_up_question"] = follow_up

    if data.get("answerable") and not kept_points:
        # The sources are on topic but no written claim survived writing/checking: show the provisions themselves
        # instead of wrongly saying the documents have nothing.
        res.update(mode="retrieval_only", answerable=False, steps=[],
                   answer="I could not write a reliable summary for your situation. These are the most relevant "
                          "provisions in our legal documents:",
                   citations=_dedupe([format_citation(h) for h in hits[:4]]))
        return res

    if not data.get("answerable"):
        res.update(mode="no_answer", answerable=False, steps=[],
                   answer=("I could not find a reliable answer to this in the legal documents I have. "
                           + HELPLINE["text"] + " A lawyer or your District Legal Services Authority can advise on "
                           "your specific case."))
        return res

    cited = sorted({c["source"] for c in keep})
    res.update(answerable=True, answer=" ".join(c["text"] for c in kept_points), steps=[c["text"] for c in kept_steps][:5],
               citations=_dedupe([format_citation(hits[n - 1]) for n in cited]))
    step("done", f"Answer ready in {time.time() - t0:.0f}s")
    return res
