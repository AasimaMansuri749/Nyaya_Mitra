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
import re
import time

from . import agent_prompts as P
from . import config, llm
from .answer import _base, _dedupe, _parse_json, _remove_unsupported_sections, format_citation
from .app_info import no_answer_reply, out_of_scope_reply
from .case_state import asks_known, case_record, contradicts, extract_facts, is_draft_request, merge_facts, you_told_me
from .guide import (MAX_ROUNDS, SCENARIOS, detect_scenario, fact_points, follow_up_questions, looks_off_topic,
                    scenario_note, situation_explanation)
from .retrieve import SOURCE_WEIGHT, citation, search

MAX_QUERIES = 4            # one search per important part of the question
REPORT_QUERY = "how to report cyber financial fraud helpline 1930 national cybercrime reporting portal"
# When the bank says the user authorised it (e.g. "authenticated with your UPI PIN") and the user denies it, the rule
# that matters is who has to prove what.
BURDEN_QUERY = "burden of proving customer liability unauthorised electronic banking transaction lies on the bank"


def _draft_reply(question, facts, trace):
    """'Draft a complaint to my bank': the letter itself is built by guide.py from the confirmed facts only, so no model
    call is needed. The answer says what went into it and what the user still has to fill in."""
    res = _base("guide_only", question, [])
    told = you_told_me(facts)
    to_bank = bool(re.search(r"\bbank\b", question, re.I))
    answer = ("Here is a formal complaint " + ("to your bank" if to_bank else "you can send") + ", written only from the "
              "facts you have given me. The full letter is under **Complaint templates** below, with a copy button.")
    if told:
        answer += "\n\n**Facts included in the letter:**\n" + "\n".join(f"- {t}" for t in told)
    answer += ("\n\n**Before you send it, fill in the [brackets]:**\n"
               "- the date and time of the transaction, and the transaction ID / UTR\n"
               "- your name, account number (last 4 digits) and registered mobile number\n"
               "- the date, time and reference number of your report to the bank, if you have them\n"
               "- the 1930 / cybercrime.gov.in acknowledgement number if you reported there; otherwise delete that line"
               "\n\nDo not add anything you are not sure of. Keep a copy and ask the bank for a complaint number.")
    res.update(answerable=True, answer=answer, follow_up_question="", facts=facts, trace=trace)
    return res

# How the answer is laid out when it has several kinds of points (a short answer stays one paragraph).
PART_ORDER = ["rule", "applies", "next"]
PART_HEADING = {"rule": "What the rule says", "applies": "What it means for you", "next": "What happens next"}

# A sentence that promises an outcome is never shown, whatever the fact-checker says.
PROMISE = re.compile(r"\b(?:you will (?:definitely |surely |certainly )?(?:get|receive|recover|be refunded)|"
                     r"guarantee[ds]?|definitely|certainly)\b", re.I)
# The situation summary and "still unclear" notes are not checked against a source, so they may not carry law,
# links or promises. The summary also may not reach a conclusion about liability or refunds.
LAW_OR_LINK = re.compile(r"\b(?:section|sec\.|rbi|circular|ipc|bns|ombudsman|https?://|www\.)|\.gov\b|\.in\b", re.I)
CONCLUSION = re.compile(r"\b(?:liab\w*|entitled|refund\w*|reimburs\w*|compensat\w*)\b", re.I)


def _fuse(rankings, k):
    """Reciprocal Rank Fusion over several ranked lists: a chunk found by many searches rises to the top.
    Official rules (RBI directions, statutes, procedures) weigh more than judgments and background reading."""
    score, by_id = {}, {}
    for ranking in rankings:
        for rank, h in enumerate(ranking, 1):
            w = SOURCE_WEIGHT.get(h.get("source_type"), 0.7)
            score[h["id"]] = score.get(h["id"], 0) + w / (60 + rank)
            by_id.setdefault(h["id"], h)
    return [by_id[i] for i in sorted(score, key=score.get, reverse=True)[:k]]


def _clean_claims(items, n_sources):
    """Keep only well-formed {text, source} items whose source number really exists (and their part, if any)."""
    out = []
    for it in items or []:
        if isinstance(it, dict) and isinstance(it.get("text"), str) and it["text"].strip() \
                and isinstance(it.get("source"), int) and 1 <= it["source"] <= n_sources:
            c = {"text": it["text"].strip(), "source": it["source"]}
            if "part" in it:
                c["part"] = it["part"] if it["part"] in PART_ORDER else "rule"
            out.append(c)
    return out


def _unsourced_ok(text, convo, allow_outcome):
    """Keep an unsourced sentence (summary / unknowns) only if it adds no law, link, promise or new number."""
    text = (text or "").strip() if isinstance(text, str) else ""
    if not text or LAW_OR_LINK.search(text) or PROMISE.search(text):
        return ""
    if not allow_outcome and CONCLUSION.search(text):
        return ""
    plain = convo.replace(",", "")
    if any(n.replace(",", "") not in plain for n in re.findall(r"\d[\d,]*", text)):
        return ""
    return text


def _body(points):
    """Short answers stay one paragraph; fuller ones get a heading per part (rule -> applies -> next)."""
    parts = {p.get("part", "rule") for p in points}
    if len(points) < 3 or len(parts) < 2:
        return " ".join(p["text"] for p in points)
    blocks = []
    for part in PART_ORDER:
        items = [p["text"] for p in points if p.get("part", "rule") == part]
        if items:
            blocks.append(f"**{PART_HEADING[part]}:**\n" + "\n".join(f"- {t}" for t in items))
    return "\n\n".join(blocks)


def run_agent(question, category=None, history=None, on_event=None, verify=None):
    t0 = time.time()
    history = history or []
    trace = []

    def step(name, detail):
        trace.append({"step": name, "detail": detail, "seconds": round(time.time() - t0, 1)})
        if on_event:
            on_event(name, detail)

    question = question.strip()

    # A general question with nothing to do with fraud, banking or the law is turned away at once. This looks at the
    # latest message alone, so it also works in the middle of a fraud chat, and it saves a slow model call.
    if looks_off_topic(question):
        step("decide", "This is outside banking, UPI and loan fraud")
        res = out_of_scope_reply(question, facts={"in_scope": False})
        res["trace"] = trace
        return res

    # The case so far: every user message, oldest first. Facts the user stated explicitly are rebuilt from it on every
    # turn (case_state.py), so a follow-up like "I did not share any OTP" updates the case instead of starting a new one.
    user_turns = [m["text"] for m in history if m["role"] == "user"] + [question]
    convo = " ".join(user_turns)
    explicit = extract_facts(user_turns)
    # In a follow-up, only acknowledge what the latest message ADDED (the rest was acknowledged before).
    new_facts = previous = None
    if len(user_turns) > 1:
        prev_text = " ".join(user_turns[:-1])
        prev_facts = merge_facts({}, extract_facts(user_turns[:-1]), prev_text)
        previous = (prev_text, prev_facts)          # what the conversation looked like before this message
        before = you_told_me(prev_facts)
        new_facts = [t for t in you_told_me(explicit) if t not in before]

    # "Draft a complaint using what I told you": the letter comes from the confirmed facts, no model call needed.
    if is_draft_request(question) and len(user_turns) > 1 and (explicit["authorised"] != "unknown" or explicit["amount"]):
        step("draft", "Preparing your complaint from the facts you gave")
        facts = merge_facts({"in_scope": True, "category": "upi_fraud" if explicit["payment_mode"] == "UPI"
                             else "banking_fraud", "situation": ""}, explicit, convo)
        return _draft_reply(question, facts, trace)

    # ------------------------------------------------------------------ 1. UNDERSTAND
    step("understand", "Reading your situation")
    try:
        u = _parse_json(llm.chat(P.understand_messages(question, history, case_record(explicit)),
                                 schema=P.UNDERSTAND_SCHEMA, max_tokens=500, timeout=150)) or {}
    except llm.LLMUnavailable as e:
        # No model available: still return the most relevant provisions rather than failing.
        hits = search(question, k=config.CONTEXT_K, category=category)
        res = _base("retrieval_only", question, hits)
        res.update(answer="The AI service is not running right now. Here are the most relevant provisions from our "
                          "legal documents:", citations=_dedupe([format_citation(h) for h in hits[:4]]),
                   warnings=[str(e)], follow_up_question="", facts={}, trace=trace)
        return res
    u.setdefault("in_scope", True)
    # What the user clearly said wins over the model's reading (and the model may not invent an OTP leak).
    u = merge_facts(u, explicit, convo)
    # What kind of fraud it is changes who bears the loss; tell the writing step (see guide.scenario_note).
    # The user's own statement wins: if they say they did not make or approve the payment, never tell the writer otherwise.
    u["scenario_note"] = "" if u.get("authorised") == "no" else scenario_note(convo, u)

    if not u["in_scope"]:
        step("decide", "This is outside banking, UPI and loan fraud")
        res = out_of_scope_reply(question, facts=u)     # says what the question looks like and where to take it
        res["trace"] = trace
        return res
    step("understand", f"Situation: {u.get('situation', '')}")

    cat = category or (u.get("category") if u.get("category") != "other" else None)

    # ------------------------------------------------------------------ 2. SEARCH (tool use)
    queries = [q.strip() for q in u.get("search_queries", []) if isinstance(q, str) and q.strip()][:MAX_QUERIES]
    if u.get("bank_response") and u.get("authorised") == "no":
        queries.insert(0, BURDEN_QUERY)
    if u.get("money_lost") == "yes" and REPORT_QUERY not in queries:
        queries.append(REPORT_QUERY)
    all_queries = [question] + queries
    rankings = []
    for q in all_queries:
        step("search", f"Searching legal documents: “{q[:90]}”")
        rankings.append(search(q, k=4, category=cat))
    hits = _fuse(rankings, config.AGENT_CONTEXT_K)
    step("search", f"Found {len(hits)} relevant passages")
    if not hits:
        res = no_answer_reply(u.get("situation", ""), u.get("money_lost", "unknown"), facts=u)
        res["trace"] = trace
        return res

    # ------------------------------------------------------------------ 3. COMPOSE
    step("compose", "Writing the answer from the sources")
    context = P.build_context(hits, citation)          # each source labelled: official rule / judgment / background
    facts = P.facts_block(u)
    try:
        data = _parse_json(llm.chat(P.compose_messages(question, facts, context, convo if len(user_turns) > 1 else ""),
                                    schema=P.COMPOSE_SCHEMA, max_tokens=1100)) or {}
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
    dropped = contradicted = 0
    for c in claims:      # (a) a cited section number must exist in the CITED source; (b) no promised outcome
        text, d = _remove_unsupported_sections(c["text"], hits[c["source"] - 1]["text"])
        if d or not text.strip() or PROMISE.search(c["text"]):
            c["drop"] = True
            dropped += 1
        elif contradicts(c["text"], u):     # (c) says the opposite of what the user confirmed ("since you shared your PIN")
            c["drop"] = True
            dropped += 1
            contradicted += 1
    do_verify = config.AGENT_VERIFY if verify is None else verify
    if do_verify and claims:
        step("verify", "Fact-checking each claim against its source")
        used = sorted({c["source"] for c in claims})
        sources_text = "\n\n".join(f"[{n}] {hits[n - 1]['text'].split(chr(10), 1)[-1][:config.CONTEXT_CHARS]}" for n in used)
        try:
            verdicts = (_parse_json(llm.chat(P.verify_messages(claims, sources_text, facts, question), schema=P.VERIFY_SCHEMA,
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
    if contradicted:
        res["warnings"].append(f"removed {contradicted} claim(s) that contradicted what the user said")
    if dropped:
        res["warnings"].append(f"removed {dropped} claim(s) the sources did not support")
        step("verify", f"Removed {dropped} unsupported claim(s)")

    keep = [c for c in claims if not c.get("drop")]
    kept_points = [c for c in keep if c["kind"] == "point"]
    kept_steps = [c for c in keep if c["kind"] == "step"]

    # ------------------------------------------------------------------ 5. ASSEMBLE + FOLLOW-UP
    # What to ask next. For a recognised kind of fraud we ask our own questions for THAT kind (when, how soon the bank was
    # told, who received the money ...), skipping what the user already said. The model's question is only used when we
    # cannot tell the kind of fraud, because its question was often generic (e.g. "did you share an OTP?" for a UPI payment).
    rounds = sum(1 for m in history if m["role"] == "assistant")
    # The user never mentioned an OTP or PIN, and in this kind of fraud they paid by their own choice, so a sentence about
    # "if you shared an OTP/PIN ..." is a generic leftover that only confuses. Drop it.
    scenario = detect_scenario(convo, u)
    kind = (SCENARIOS.get(scenario) or {}).get("bank_letter")
    if kind == "authorised" and u.get("shared_credentials", "unknown") == "unknown" \
            and not re.search(r"\b(?:otp|pin|cvv|password)\b", convo, re.I):
        kept_points = [c for c in kept_points if not re.search(r"\b(?:otp|pin|cvv)\b", c["text"], re.I)]
    ours = follow_up_questions(convo, u, rounds)
    if scenario:
        follow_up = ours
    else:
        # The model's questions are checked against the case record: never ask for something the user already said.
        candidates = [data.get("follow_up_question")] + list(u.get("missing_info") or [])
        follow_up = next((q.strip() for q in candidates if isinstance(q, str) and q.strip() and not asks_known(q, u)), "")
        follow_up = (follow_up or ours) if rounds < MAX_ROUNDS else ""
    res["follow_up_question"] = follow_up

    if (data.get("answerable") and not kept_points) or (not data.get("answerable") and scenario):
        # The sources are on topic (or we recognise the kind of fraud) but no written claim survived writing and
        # checking. Do NOT answer with a bare list of provisions: explain the situation from our own curated rules (RBI
        # circular on customer liability, who bears the loss for this kind of fraud) applied to the facts the user gave.
        res.update(mode="guide_only", answerable=True, steps=[], answer=situation_explanation(convo, u, new_facts, previous),
                   citations=_dedupe([format_citation(h) for h in hits[:4]]))
        res["warnings"].append("explanation written from our curated guide; the model's own wording could not be verified")
        step("done", f"Answer ready in {time.time() - t0:.0f}s")
        return res

    if not data.get("answerable"):
        # Keep the sources we searched and the facts we understood; only the wording and next steps change.
        no_answer_reply(u.get("situation", ""), u.get("money_lost", "unknown"), result=res)
        res["follow_up_question"] = follow_up
        return res

    cited = sorted({c["source"] for c in keep})
    # Layout: (A) the model's one-line understanding of the problem, then where THIS user stands (bank told or not,
    # OTP shared or not, from our curated rules), then (B, C, E) the sourced points grouped as rule / what it means for
    # you / what happens next, then what is still unclear. The steps (D) are shown separately by the page.
    blocks = []
    if new_facts is not None:
        # A follow-up: note only what this message added (written by us from the case record, so it cannot drift).
        if new_facts:
            blocks.append("**Noted from your message:**\n" + "\n".join(f"- {t}" for t in new_facts))
    else:
        summary = _unsourced_ok(data.get("situation"), convo, allow_outcome=False)
        if summary and not contradicts(summary, u):
            blocks.append(summary)
    where = fact_points(convo, u)
    if previous:                                    # a follow-up: only what follows from the NEW facts
        already = set(fact_points(*previous))
        where = [p for p in where if p not in already]
    if where:
        blocks.append("**Where you stand now:**\n" + "\n".join(f"- {p}" for p in where))
    blocks.append(_body(kept_points))
    unknowns = [t for t in (_unsourced_ok(x, convo, allow_outcome=True) for x in (data.get("unknowns") or [])[:2])
                if t and not contradicts(t, u)]
    if unknowns:
        blocks.append("**What is still unclear:**\n" + "\n".join(f"- {t}" for t in unknowns))
    answer = "\n\n".join(b for b in blocks if b)
    res.update(answerable=True, answer=answer, steps=[c["text"] for c in kept_steps][:5],
               citations=_dedupe([format_citation(hits[n - 1]) for n in cited]))
    step("done", f"Answer ready in {time.time() - t0:.0f}s")
    return res
