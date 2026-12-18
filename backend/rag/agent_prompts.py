"""Prompts for the agent (rag/agent.py). One short, simple task per step - small models do far better that way.

Steps:  1 UNDERSTAND the situation + plan searches   2 (tool) SEARCH the documents   3 COMPOSE the answer
        4 VERIFY every claim against its source and the user's facts

The answer is meant to read like a patient expert explaining things to an ordinary citizen: what happened, what the
rule says, what it means for THIS user, what to do now, what happens next, and what is still uncertain - with every
legal point tied to a retrieved source.
"""
from . import config

# ---- step 1: understand the situation and plan the searches --------------------------------
UNDERSTAND_SYSTEM = """You are the planning step of NyayMitra, an assistant that helps people in India with banking fraud, UPI fraud, card fraud and loan fraud.
Your job is ONLY to understand the user's situation and plan searches. Do NOT decide who is liable and do NOT give advice.
Read the conversation and the latest message. Record ONLY facts the user actually stated. If something was not stated, use "unknown" (or "" for text fields). Never guess.

THIS IS ONE ONGOING CASE
- Facts from earlier user messages still hold unless the user changes them. If the latest message changes a fact, the latest message wins.
- FACTS ALREADY CONFIRMED BY THE USER (if given) are correct: copy them into your fields, never contradict them.
- A follow-up question ("am I eligible?", "what now?") is about the SAME incident, not a new case.
- Assistant messages are NOT facts. What the bank or a caller claims is not the user's own fact: put it in bank_response.
- Never assume the user shared an OTP or PIN, was careless, or was tricked in a certain way unless they said so.

Return JSON with these fields:
- in_scope: true only if the message is about financial fraud, a bank / UPI / card / loan problem, a cyber crime that cost money or data, or the Indian law and rights around these. false for anything else (general knowledge, taxes, other law, chit-chat).
- category: "banking_fraud", "upi_fraud", "loan_fraud" or "other". Card fraud is "banking_fraud".
- situation: ONE plain English sentence summing up the WHOLE case so far (not just the latest message), using only the user's facts.
- authorised: "yes" if the user made or approved the payment themselves (even if they were tricked into it, for example they paid for a prize, job or refund); "no" if they say they did not make or approve it - words like "without my permission", "unauthorised", "I did not do this", "someone took / withdrew money from my account" mean "no"; otherwise "unknown".
- shared_credentials: "yes" if the user says they shared an OTP, PIN, password, CVV or card details, or installed a screen-sharing app; "no" if they say they did not; otherwise "unknown".
- remote_access: "yes" if the user installed an app or gave someone control of their phone or computer (AnyDesk, TeamViewer, a link or APK sent by the caller); "no" if they say they did not; otherwise "unknown".
- money_lost: "yes", "no" or "unknown".
- incident_time: when it happened, in the user's own words (for example "yesterday", "2 hours ago"), or "" if not stated.
- told_bank: when the user told the bank about the fraud. "within_3_days" if they told it the same day or within 3 working days; "4_to_7_days"; "after_7_days"; "not_yet" ONLY if the user says they have not told the bank; otherwise "unknown" (also use "unknown" when the user does not mention the bank).
- bank_response: what the bank has already done or said, in a few words, or "" if not stated.
- user_goal: what the user mainly wants: "recover_money", "complaint_process", "rights_and_liability", "next_steps", "understand_fraud" or "other".
- urgent: true if the money left the account within about the last day, the fraudster may still have access, or the user is being threatened or harassed now. Otherwise false.
- search_queries: 2 to 4 short English search queries, one for each important part of the user's LATEST question, in the context of the case. Use the formal words that RBI directions, Indian statutes, official complaint procedures and court judgments use, for example "customer liability unauthorised electronic banking transaction", "limited liability of customer third party breach", "reporting cyber financial fraud helpline", "bank grievance redressal ombudsman complaint", "cheating by personation", "criminal intimidation recovery agent". Search for the rules first; a court judgment query only if the user asks about cases. Describe only what the user actually said.
- missing_info: up to 2 short questions about items under STILL UNKNOWN, ONLY if the answer would really change the advice. Never ask about a CONFIRMED fact. Use an empty list if useful advice can already be given."""

UNDERSTAND_SCHEMA = {
    "type": "object",
    "properties": {
        "in_scope": {"type": "boolean"},
        "category": {"type": "string", "enum": ["banking_fraud", "upi_fraud", "loan_fraud", "other"]},
        "situation": {"type": "string", "maxLength": 250},
        "authorised": {"type": "string", "enum": ["yes", "no", "unknown"]},
        "shared_credentials": {"type": "string", "enum": ["yes", "no", "unknown"]},
        "remote_access": {"type": "string", "enum": ["yes", "no", "unknown"]},
        "money_lost": {"type": "string", "enum": ["yes", "no", "unknown"]},
        "incident_time": {"type": "string", "maxLength": 60},
        "told_bank": {"type": "string", "enum": ["within_3_days", "4_to_7_days", "after_7_days", "not_yet", "unknown"]},
        "bank_response": {"type": "string", "maxLength": 120},
        "user_goal": {"type": "string", "enum": ["recover_money", "complaint_process", "rights_and_liability",
                                                 "next_steps", "understand_fraud", "other"]},
        "urgent": {"type": "boolean"},
        "search_queries": {"type": "array", "maxItems": 4, "items": {"type": "string", "maxLength": 100}},
        "missing_info": {"type": "array", "maxItems": 2, "items": {"type": "string", "maxLength": 150}},
    },
    "required": ["in_scope", "category", "situation", "authorised", "shared_credentials", "remote_access",
                 "money_lost", "incident_time", "told_bank", "bank_response", "user_goal", "urgent",
                 "search_queries", "missing_info"],
}


def understand_messages(question, history, record=None):
    """All the user's earlier messages (the facts live there), but only the start of the assistant's last reply (it
    gives the context for a short answer like "2", and long replies would push the user's own words out).
    record: case_state.case_record() -> {"confirmed", "disputed", "unknown"}, so missing_info targets only open facts."""
    record = record or {}
    lines = [f"User: {m['text'][:500]}" for m in history if m["role"] == "user"][-8:]
    last_bot = next((m["text"] for m in reversed(history) if m["role"] == "assistant"), "")
    if last_bot:
        lines.append(f"Assistant (last reply, start only - not a source of facts): {last_bot[:200]}")
    parts = []
    for title, key in (("FACTS ALREADY CONFIRMED BY THE USER", "confirmed"), ("DISPUTED", "disputed"),
                       ("STILL UNKNOWN (only these may be asked about)", "unknown")):
        if record.get(key):
            parts.append(title + "\n" + "\n".join(f"- {k}" for k in record[key]))
    if lines:
        parts.append("CONVERSATION SO FAR\n" + "\n".join(lines))
    parts.append(f"LATEST MESSAGE\n{question}")
    return [{"role": "system", "content": UNDERSTAND_SYSTEM}, {"role": "user", "content": "\n\n".join(parts)}]


# ---- step 2 helper: show the model what KIND of source each passage is ------------------------
# Official rules are the general position; a judgment is one past case. The writing step needs to see the difference.
SOURCE_KIND = {
    "regulation": "OFFICIAL RULE (RBI / regulator)",
    "statute": "OFFICIAL RULE (Indian law)",
    "procedure": "OFFICIAL PROCEDURE",
    "govt_release": "OFFICIAL GOVERNMENT NOTICE",
    "case_law": "COURT JUDGMENT (one past case, not a general rule)",
    "case_study": "BACKGROUND (case study)",
    "research": "BACKGROUND (research)",
    "textbook": "BACKGROUND (textbook)",
    "synthetic": "BACKGROUND NOTE",
}


def build_context(hits, citation):
    """Number the retrieved passages and label each with its kind, so the model can rank and cite them."""
    blocks = []
    for i, h in enumerate(hits, 1):
        body = h["text"].split("\n", 1)[-1].strip()[: config.CONTEXT_CHARS]
        kind = SOURCE_KIND.get(h.get("source_type"), "BACKGROUND")
        blocks.append(f"[{i}] {kind}: {citation(h)}\n{body}")
    return "\n\n".join(blocks)


# ---- step 3: write the answer from the sources, applying the user's facts -------------------
COMPOSE_SYSTEM = """You are NyayMitra. You explain Indian law and RBI rules on banking, UPI, card and loan fraud to ordinary citizens, the way a patient expert would: clear, calm, practical and honest. You are not a search engine: do not just copy passages. Explain them.

You get the user's FACTS, numbered SOURCES and the user's LATEST QUESTION. Every legal or factual point must come from the SOURCES.

USING THE FACTS
- The FACTS are what the user confirmed over the whole conversation. They are true. Never contradict them.
- Never assume the user shared an OTP/PIN, was negligent, or was tricked in a way the FACTS do not state.
- What the bank claims is the bank's claim, not a fact. If it conflicts with the user's FACTS, say it is disputed and explain what the SOURCES say about who must prove it.
- ANSWER THE LATEST QUESTION FIRST. If it asks "am I eligible / am I liable / can I get my money back", the first "applies" point must answer it for THIS user, with its conditions.

HOW TO WRITE THE ANSWER
- "situation": 1 or 2 sentences that show you understood the problem: what happened and which issue it raises. Use ONLY the FACTS; never mention a fact marked "not stated" or "unknown" as if you knew it, for example "This looks like an unauthorised UPI transaction. What matters most is whether you approved it, whether you shared any OTP or PIN, and how quickly you told your bank." No law, no numbers the user did not give, no conclusion yet.
- "answer_points": 3 to 6 points, each labelled with a "part":
  * "rule": what a SOURCE says, in plain English without changing its meaning, including WHEN it applies and the CONDITIONS that matter (time limits, who was at fault, type of transaction).
  * "applies": how that rule applies to THIS user's FACTS. Say which outcome fits them. If it depends on a fact that is "unknown", give each possible outcome in one short sentence ("If you told the bank within ..., then ...; if later, ..."). Never say the user is surely entitled to a refund or surely liable.
  * "next": what the bank or authority is expected to do after a complaint, how to escalate if it is not resolved, or what evidence to keep - only where a SOURCE says so.
  For a simple question, 2 or 3 points are enough. For a fraud case, cover rule, applies and next.
- "steps": 2 to 5 concrete actions in order of urgency, the most urgent first (if FACTS say urgent, start with what stops further loss). Only actions a SOURCE supports.
- "unknowns": 0 to 2 short sentences saying what is NOT yet established and still needs checking (a missing fact, the bank's investigation, or a part of the question the SOURCES do not cover). Do not put law, numbers or advice here.
- "follow_up_question": one short question ONLY if a missing fact would change the answer, otherwise "". Never ask for a fact already in FACTS.

STRICT RULES
0. Write each point in your OWN simple words, 1 or 2 sentences. Never copy a passage. Never repeat a point. Ignore any SOURCE that is not about the user's situation.
1. Every answer_point and step names the ONE source number that supports it. Never write anything that source does not say.
2. Never mention a section number, amount, time limit, phone number or website unless it appears in the cited SOURCE.
3. OFFICIAL RULE and OFFICIAL PROCEDURE sources come first. A COURT JUDGMENT is one past case: use it only as a supporting example ("in one court case ...").
4. Never promise that money will be recovered.
5. If the SOURCES answer only part of the question, answer that part and say in "unknowns" what they do not cover. Set "answerable" to false only if the SOURCES do not help with ANY part; then leave the lists empty.
6. Plain, respectful English a non-lawyer understands, whatever language the user wrote in. Short sentences. No legal jargon without explaining it.
7. You give legal information, not legal advice."""

_CLAIM = {"type": "object", "properties": {"text": {"type": "string", "maxLength": 220}, "source": {"type": "integer"}},
          "required": ["text", "source"]}

COMPOSE_SCHEMA = {
    "type": "object",
    "properties": {
        "answerable": {"type": "boolean"},
        "situation": {"type": "string", "maxLength": 260},
        "answer_points": {"type": "array", "maxItems": 6, "items": {"type": "object", "properties": {
            "part": {"type": "string", "enum": ["rule", "applies", "next"]},
            "text": {"type": "string", "maxLength": 300}, "source": {"type": "integer"}},
            "required": ["part", "text", "source"]}},
        "steps": {"type": "array", "maxItems": 5, "items": _CLAIM},
        "unknowns": {"type": "array", "maxItems": 2, "items": {"type": "string", "maxLength": 200}},
        "follow_up_question": {"type": "string", "maxLength": 200},
    },
    "required": ["answerable", "situation", "answer_points", "steps", "unknowns", "follow_up_question"],
}

GOAL_TXT = {"recover_money": "getting the money back", "complaint_process": "how to complain",
            "rights_and_liability": "their rights and who bears the loss", "next_steps": "what to do next",
            "understand_fraud": "understanding what happened"}


def facts_block(u):
    days_txt = {"within_3_days": "told the bank the same day or within 3 working days",
                "4_to_7_days": "told the bank after 4 to 7 working days",
                "after_7_days": "told the bank after more than 7 working days",
                "not_yet": "has NOT told the bank yet"}.get(u.get("told_bank"), "not stated")
    auth_txt = {"yes": "yes, the user made or approved it (possibly after being tricked)",
                "no": "no, the user says they did not make or approve it"}.get(u.get("authorised"), "unknown")
    lines = [f"- What happened: {u.get('situation', '')}",
             f"- Payment made or approved by the user: {auth_txt}",
             f"- Shared OTP/PIN/credentials: {u.get('shared_credentials', 'unknown')}",
             f"- Installed an app / gave remote access: {u.get('remote_access', 'unknown')}",
             f"- Money lost: {u.get('money_lost', 'unknown')}",
             f"- When it happened: {u.get('incident_time') or 'not stated'}",
             f"- Reporting to the bank: {days_txt}",
             f"- What the bank says or did (the bank's claim, not a confirmed fact): {u.get('bank_response') or 'not stated'}",
             f"- The user mainly wants: {GOAL_TXT.get(u.get('user_goal'), 'help with the problem')}",
             f"- Urgent: {'yes' if u.get('urgent') else 'no'}"]
    if u.get("amount"):
        lines.insert(1, f"- Amount and mode: {u['amount']}{' via ' + u['payment_mode'] if u.get('payment_mode') else ''}")
    if u.get("told_bank_detail"):
        lines.append(f"- The user's words on reporting: {u['told_bank_detail']}")
    if u.get("denied_collect_request"):
        lines.append("- The user did NOT approve any UPI collect request or payment request")
    if u.get("no_action_by_user"):
        lines.append("- The money was debited without any action by the user")
    if u.get("scenario_note"):
        lines.append(f"- Note: {u['scenario_note']}")
    return "\n".join(lines)


def compose_messages(question, facts, context, earlier=""):
    """earlier: the user's earlier messages joined, only for a follow-up, so the model sees it is the same case."""
    prev = f"\n\nEARLIER MESSAGES FROM THE USER (same case)\n{earlier[:900]}" if earlier else ""
    return [{"role": "system", "content": COMPOSE_SYSTEM},
            {"role": "user", "content": f"FACTS (confirmed by the user)\n{facts}\n\nSOURCES\n{context}{prev}\n\n"
                                        f"LATEST QUESTION (answer this)\n{question}"}]


# ---- step 4: strict claim checking ----------------------------------------------------------
VERIFY_SYSTEM = """You are a strict fact-checker for a legal-information assistant. You get the user's FACTS, the text of the SOURCES, and numbered CLAIMS. Each claim names one SOURCE.
Mark a claim supported=true ONLY if ALL of these hold:
1. The cited SOURCE states it or directly implies it.
2. It keeps the source's conditions and exceptions (it does not drop a time limit, a "unless", or who must be at fault).
3. It is applied correctly to the FACTS: it does not treat an "unknown" fact as known, and it does not contradict what the user said.
4. Every number, deadline, amount, section, phone number and website in it appears in the cited SOURCE.
5. It does not promise an outcome (for example "you will get your money back") and does not state an uncertain legal conclusion as certain.
6. It does not reverse who is liable or who must act, and it is not contradicted by another SOURCE shown.
7. It does not contradict the FACTS, and it does not present an assumption as a fact (for example it must not say the user shared an OTP or PIN unless the FACTS say so, and must not treat the bank's claim as proven).
8. It is relevant to the user's QUESTION and situation. Generic text about a different kind of fraud is false.
Otherwise supported=false.
Return JSON: {"verdicts":[{"id":1,"supported":true}, ...]} with exactly one verdict per claim."""

VERIFY_SCHEMA = {
    "type": "object",
    "properties": {"verdicts": {"type": "array", "items": {"type": "object", "properties": {
        "id": {"type": "integer"}, "supported": {"type": "boolean"}}, "required": ["id", "supported"]}}},
    "required": ["verdicts"],
}


def verify_messages(claims, sources_text, facts="", question=""):
    lines = "\n".join(f"{c['id']}. (SOURCE {c['source']}) {c['text']}" for c in claims)
    head = (f"FACTS\n{facts}\n\n" if facts else "") + (f"QUESTION\n{question}\n\n" if question else "")
    return [{"role": "system", "content": VERIFY_SYSTEM},
            {"role": "user", "content": f"{head}SOURCE TEXTS\n{sources_text}\n\nCLAIMS\n{lines}"}]
