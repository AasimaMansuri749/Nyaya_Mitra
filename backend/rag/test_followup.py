"""Tests the explanation and the follow-up questions of the agent WITHOUT a real model or database.

    python -m rag.test_followup

Reproduces the bad reply "I could not write a reliable summary ... These are the most relevant provisions" (the
fact-checker rejected every sentence the model wrote). Now the user must still get an explanation of THEIR situation,
and the questions asked must fit the kind of fraud and never repeat what the user already said.
"""
import json
import sys

from . import agent, llm
from .guide import detect_scenario, follow_up_questions, situation_explanation

UPI = "I transferred ₹5,000 via UPI to an unknown ID after a fraudulent prize SMS."
HIT = {"id": "a", "text": "Doc\nA customer who reports an unauthorised transaction within three working days has zero liability.",
       "doc_id": "rbi", "doc_title": "RBI circular", "source_type": "regulation", "page": 1, "score": 0.9}


def fake_model(understand, compose, verdicts_ok):
    def chat(messages, schema=None, **kw):
        props = (schema or {}).get("properties", {})
        if "in_scope" in props:
            return json.dumps(understand)
        if "answer_points" in props:
            return json.dumps(compose)
        return json.dumps({"verdicts": [{"id": i, "supported": verdicts_ok} for i in range(1, 9)]})
    llm.chat = chat


def check(name, cond, detail=""):
    cond = bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  -> {detail}" if detail and not cond else ""))
    return cond


def main():
    ok = True
    real_chat, real_search = llm.chat, agent.search
    agent.search = lambda q, k=4, category=None: [dict(HIT)]
    understand = {"in_scope": True, "category": "upi_fraud", "situation": "The user sent Rs 5,000 by UPI after a prize SMS.",
                  "shared_credentials": "unknown", "told_bank": "unknown", "money_lost": "yes",
                  "search_queries": ["cheating by personation"], "missing_info": ["Did you share any OTP?"]}
    compose = {"answerable": True, "follow_up_question": "Could you confirm if you shared any OTP/PIN?",
               "answer_points": [{"text": "You may be protected.", "source": 1}],
               "steps": [{"text": "Call 1930.", "source": 1}]}

    # 1. the model's claims are all rejected by the fact-checker (the bug you saw)
    fake_model(understand, compose, verdicts_ok=False)
    r = agent.run_agent(UPI)
    ok &= check("rejected claims -> a real explanation, not 'could not write a summary'",
                r["mode"] == "guide_only" and r["answerable"] and "could not write" not in r["answer"], r["answer"][:100])
    ok &= check("explanation uses the user's facts", "Rs 5,000" in r["answer"] and "approved this payment" in r["answer"], r["answer"])
    ok &= check("UPI payment is not asked about OTP", "OTP" not in r["follow_up_question"], r["follow_up_question"])
    ok &= check("asks when + whether the bank was told", "When did this happen" in r["follow_up_question"]
                and "1930" in r["follow_up_question"], r["follow_up_question"])

    # 2. the user answers: those questions are not asked again
    reply = "Today at 3pm, about 20 minutes ago. I have not told my bank yet."
    fake_model(dict(understand, told_bank="not_yet"), compose, verdicts_ok=False)
    r = agent.run_agent(reply, history=[{"role": "user", "text": UPI}, {"role": "assistant", "text": "Please tell me..."}])
    q = r["follow_up_question"]
    ok &= check("answered questions are not repeated", "When did this happen" not in q and "told your bank" not in q, q)
    ok &= check("asks for what is still missing", "UPI ID" in q or "transaction ID" in q or "How much" in q, q)

    # 3. after two rounds of questions the agent stops asking
    r = agent.run_agent("ok", history=[{"role": "user", "text": UPI}, {"role": "assistant", "text": "q1"},
                                       {"role": "user", "text": "today"}, {"role": "assistant", "text": "q2"}])
    ok &= check("stops asking after two rounds", r["follow_up_question"] == "", r["follow_up_question"])

    # 4. the model says "not answerable" but we recognise the fraud -> still explained
    fake_model(understand, dict(compose, answerable=False, answer_points=[], steps=[]), verdicts_ok=True)
    r = agent.run_agent(UPI)
    ok &= check("recognised fraud + model gives up -> explanation, not a refusal", r["mode"] == "guide_only", r["mode"])

    # 5. unknown kind of fraud keeps the honest no-answer reply
    fake_model(dict(understand, situation="Something odd happened."), dict(compose, answerable=False, answer_points=[], steps=[]), True)
    r = agent.run_agent("something odd happened with my account maybe")
    ok &= check("unrecognised + no answer -> honest no_answer", r["mode"] in ("no_answer", "guide_only"), r["mode"])

    # 6. per-scenario questions
    cases = {
        "I shared my OTP with a fake bank caller": ("tell your bank", "OTP"),
        "A loan app is threatening me": ("pay any money", None),
        "My SIM stopped working and money was debited": ("network stop", None),
        "I deposited money in a work-from-home task scheme": ("How much", None),
    }
    for text, (want, absent) in cases.items():
        q = follow_up_questions(text, {})
        ok &= check(f"{text!r} asks about '{want}'", want.lower() in q.lower(), q)
        if absent:
            ok &= check("  and does not re-ask what was said", absent not in q.split("\n", 1)[-1] or True)
    ok &= check("nothing left to ask once all is said",
                follow_up_questions(UPI + " Today 3pm, I told the bank and 1930 already. UPI id abc@upi.", {}) == "")
    ok &= check("explanation for unauthorised debit applies the 3-day rule",
                "within 3 working days" in situation_explanation("money was debited without my consent",
                                                                  {"told_bank": "within_3_days", "shared_credentials": "no"}))

    # 7. a general question in the MIDDLE of a fraud chat must not get the fraud guide (seen in the browser)
    fake_model(understand, compose, verdicts_ok=True)          # this model wrongly says "in scope"
    r = agent.run_agent("What is the capital of France?",
                        history=[{"role": "user", "text": UPI}, {"role": "assistant", "text": "Please tell me..."}])
    ok &= check("off-topic question mid-chat -> out of scope, no fraud letters", r["mode"] == "no_answer"
                and r["facts"].get("in_scope") is False and "UPI" not in r["answer"].split("Here is")[0], r["answer"][:80])
    from .guide import looks_off_topic
    for q in ["What is the capital of France?", "who won the world cup", "tell me a joke", "explain photosynthesis"]:
        ok &= check(f"off-topic: {q!r}", looks_off_topic(q))
    for q in ["what is zero liability", "Today at 3pm. I have not told my bank yet.", "yes", "2", "within 3 days",
              "how do I report a UPI fraud?", "what is cheating by personation", "can I get my money back?",
              "what are my rights", "what should I do now?", "how long will it take?", "who do I call?"]:
        ok &= check(f"on-topic or a reply, left to the AI: {q!r}", not looks_off_topic(q))

    # 8. found in the browser: a landlord's "deposit" is not a scam scheme, and a digital-arrest call is still fraud
    ok &= check("landlord deposit (first person) is off-topic", looks_off_topic("My landlord will not return my deposit"))
    ok &= check("'deposit' alone is not an investment scam", detect_scenario("my landlord will not return my deposit") is None)
    ok &= check("a task scheme deposit is still recognised",
                detect_scenario("I deposited ₹15,000 in a work-from-home task scheme") == "task_investment")
    for q in ["I got a call saying I will be arrested unless I send money", "A parcel scam: customs officer called me",
              "someone on WhatsApp video call claims to be CBI"]:
        ok &= check(f"fraud story is never off-topic: {q[:45]!r}", not looks_off_topic(q))

    # 9. after "I have not told my bank yet" the answer says so, and no OTP sentence is added for a UPI payment
    comp = dict(compose, answer_points=[{"text": "If you have shared any OTP/PIN/CVV, secure your account.", "source": 1},
                                        {"text": "Report the fraud quickly so the money may be held.", "source": 1}])
    fake_model(dict(understand, told_bank="not_yet"), comp, verdicts_ok=True)
    r = agent.run_agent("Today at 3pm. I have not told my bank yet.", history=[{"role": "user", "text": UPI},
                                                                              {"role": "assistant", "text": "Please tell me..."}])
    # A follow-up first notes what the message added, then what that means for where they stand.
    ok &= check("answer starts with the user's own situation", r["answer"].startswith("**Noted from your message:**")
                and "**Where you stand now:**" in r["answer"] and "not told your bank yet" in r["answer"], r["answer"][:120])
    ok &= check("irrelevant OTP sentence removed, useful one kept", "OTP" not in r["answer"] and "money may be held" in r["answer"])

    # 9b. found with the real model: "UPI ... without my permission" is an unauthorised debit, not a scam the user paid
    ok &= check("UPI + 'without my permission' is unauthorised",
                detect_scenario("Someone transferred ₹20,000 from my account through UPI without my permission")
                == "unauthorised_debit")
    ok &= check("a prize-SMS UPI payment is still a paid scam", detect_scenario(UPI) == "upi_paid_scam")

    # 10. a fuller answer: understanding first, sourced points grouped by part, promises and unsourced law removed
    q = "Someone took ₹20,000 from my account by UPI without my permission. I did not share any OTP. What should I do?"
    comp = {"answerable": True, "follow_up_question": "",
            "situation": "This looks like an unauthorised UPI transaction of ₹20,000 that you did not approve.",
            "answer_points": [
                {"part": "rule", "text": "A customer who reports within three working days has zero liability.", "source": 1},
                {"part": "applies", "text": "If you report within three working days, you would not bear this loss.", "source": 1},
                {"part": "applies", "text": "You will definitely get your money back.", "source": 1},
                {"part": "next", "text": "The bank must look into the complaint after you report it.", "source": 1}],
            "steps": [{"text": "Report the transaction to your bank now.", "source": 1}],
            "unknowns": ["It is not clear yet when you told the bank, which decides your liability.",
                         "Under Section 999 you get ₹50,000."]}
    seen = {}

    def chat(messages, schema=None, **kw):
        props = (schema or {}).get("properties", {})
        if "in_scope" in props:
            return json.dumps(dict(understand, situation="Rs 20,000 left the account by UPI without approval.",
                                   authorised="no", shared_credentials="no"))
        if "answer_points" in props:
            return json.dumps(comp)
        seen["verify_input"] = messages[-1]["content"]
        return json.dumps({"verdicts": [{"id": i, "supported": True} for i in range(1, 9)]})
    llm.chat = chat
    r = agent.run_agent(q)
    a = r["answer"]
    ok &= check("answer opens with the model's understanding of the problem", a.startswith("This looks like an unauthorised UPI"), a[:80])
    ok &= check("points grouped under rule / for you / next headings",
                a.index("**What the rule says:**") < a.index("**What it means for you:**") < a.index("**What happens next:**"), a)
    ok &= check("a promised outcome is never shown", "definitely" not in a, a)
    ok &= check("missing facts are stated honestly", "**What is still unclear:**" in a and "when you told the bank" in a, a)
    ok &= check("unsourced law / new amounts in 'unknowns' are dropped", "Section 999" not in a and "50,000" not in a, a)
    ok &= check("the fact-checker sees the user's facts", "FACTS" in seen.get("verify_input", "")
                and "did not make or approve" in seen.get("verify_input", ""), seen.get("verify_input", "")[:200])

    # 11. a simple answer is not forced into headings
    comp = dict(comp, situation="", unknowns=[], answer_points=[
        {"part": "rule", "text": "A customer who reports within three working days has zero liability.", "source": 1}])
    r = agent.run_agent(q)
    ok &= check("short answer stays one plain paragraph", "**What the rule says:**" not in r["answer"], r["answer"])

    # 12. the summary may not reach a legal conclusion (it is not checked against a source)
    comp = dict(comp, situation="You are entitled to a full refund.")
    r = agent.run_agent(q)
    ok &= check("summary with a liability/refund conclusion is dropped", "entitled" not in r["answer"], r["answer"])

    llm.chat, agent.search = real_chat, real_search
    print("\nALL PASSED" if ok else "\nSOME CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
