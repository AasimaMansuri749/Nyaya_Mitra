"""Multi-turn consistency test WITHOUT a real model or database.

    python -m rag.test_case_state

Reproduces a reported bug: after "I did not share any OTP or PIN" the reply said the user HAD shared an OTP, treated
the case as OTP phishing, and pasted the user's questions into the complaint letters. Runs the five-turn conversation
through the real /api/ask dispatcher (agent + guide), with a fake model that makes exactly those mistakes.
"""
import json
import re
import sys

from . import agent, llm
from .case_state import asks_known, case_record, contradicts, extract_facts, incident_statement
from .guide import build_guide, detect_scenario, follow_up_questions, situation_explanation

TURNS = [
    "Someone transferred ₹15,000 from my bank account through UPI without my permission. What should I do?",
    "I did not share any OTP or PIN, and I reported it to my bank within 2 hours. Am I eligible for zero liability?",
    "I did not approve any UPI collect request or payment. The money was debited without any action from me.",
    "My bank says that the transaction was authenticated using my UPI PIN. What should I do now?",
    "Draft a formal complaint to my bank using all the information I have provided.",
]
HIT = {"id": "a", "text": "Doc\nZero liability of a customer arises where the unauthorised transaction is due to a third party "
       "breach and the customer notifies the bank within three working days. The burden of proving customer liability "
       "in case of unauthorised electronic banking transactions shall lie on the bank.",
       "doc_id": "rbi", "doc_title": "RBI circular", "source_type": "regulation", "page": 1, "score": 0.9}


def check(name, cond, detail=""):
    cond = bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  -> {detail}" if detail and not cond else ""))
    return cond


def bad_model(seen):
    """A model that makes the reported mistakes: forgets earlier facts and claims the user shared an OTP/PIN."""
    def chat(messages, schema=None, **kw):
        props = (schema or {}).get("properties", {})
        if "in_scope" in props:
            seen["understand"] = messages[-1]["content"]
            return json.dumps({"in_scope": True, "category": "upi_fraud", "situation": "OTP phishing.",
                               "authorised": "unknown", "shared_credentials": "yes", "remote_access": "unknown",
                               "money_lost": "unknown", "incident_time": "", "told_bank": "unknown", "bank_response": "",
                               "user_goal": "next_steps", "urgent": False, "search_queries": ["otp fraud"],
                               "missing_info": []})
        if "answer_points" in props:
            seen["compose"] = messages[-1]["content"]
            return json.dumps({"answerable": True, "situation": "", "unknowns": [], "follow_up_question": "",
                               "answer_points": [
                                   {"part": "rule", "text": "A customer who reports a third-party breach within three "
                                                            "working days has zero liability.", "source": 1},
                                   {"part": "applies", "text": "Since you shared your OTP and PIN, the bank may treat "
                                                               "this as negligence.", "source": 1},
                                   {"part": "next", "text": "The bank must prove customer liability.", "source": 1}],
                               "steps": [{"text": "Write to the bank's nodal officer.", "source": 1}]})
        seen["verify"] = messages[-1]["content"]
        return json.dumps({"verdicts": [{"id": i, "supported": True} for i in range(1, 9)]})
    return chat


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ok = True

    # 1. facts after each turn: kept, and updated by later turns
    f = [extract_facts(TURNS[:i]) for i in range(1, 6)]
    ok &= check("T1: unauthorised, Rs 15,000, UPI", f[0]["authorised"] == "no" and f[0]["amount"] == "Rs 15,000"
                and f[0]["payment_mode"] == "UPI" and f[0]["shared_credentials"] == "unknown", f[0])
    ok &= check("T2: no OTP/PIN shared, told bank within 2 hours; T1 facts kept",
                f[1]["shared_credentials"] == "no" and f[1]["told_bank"] == "within_3_days"
                and f[1]["told_bank_detail"] == "within 2 hours" and f[1]["authorised"] == "no", f[1])
    ok &= check("T3: no collect request, no action by user", f[2]["denied_collect_request"] and f[2]["no_action_by_user"]
                and f[2]["shared_credentials"] == "no", f[2])
    ok &= check("T4: the bank's PIN claim is recorded as the bank's, user still did not share",
                "authenticated using my UPI PIN" in f[3]["bank_response"] and f[3]["shared_credentials"] == "no"
                and f[3]["authorised"] == "no", f[3])
    ok &= check("a later turn overrides an earlier one", extract_facts(["I have not told my bank yet.",
                "I told my bank today."])["told_bank"] == "within_3_days")

    # 1b. silence is never a "no": "did not share OTP or PIN" leaves CVV, password and apps unknown
    ok &= check("T2: OTP and PIN 'no', CVV/password/app still unknown",
                f[1]["credentials"] == {"otp": "no", "pin": "no", "cvv": "unknown", "password": "unknown"}
                and f[1]["remote_access"] == "unknown", (f[1]["credentials"], f[1]["remote_access"]))
    rec = case_record(f[3])
    ok &= check("record: confirmed / disputed / unknown kept apart",
                any("did NOT share: OTP, PIN" in c for c in rec["confirmed"]) and rec["disputed"]
                and any("CVV or password" in u for u in rec["unknown"])
                and not any("bank was told" in u for u in rec["unknown"]), rec)

    # 1c. follow-up questions: only what is still open
    q2 = follow_up_questions(" ".join(TURNS[:2]), f[1], 1)
    ok &= check("T2: does not re-ask how soon the bank was told", not re.search(r"how soon|how long|tell your bank", q2, re.I), q2)
    ok &= check("T2: does not re-ask about OTP or PIN", not re.search(r"\bOTP\b|\bPIN\b", q2), q2)
    ok &= check("T2: asks only the open part (CVV/password/app)", "CVV or password" in q2 and "install any app" in q2, q2)
    g = extract_facts(["Someone took Rs 9,000 from my account without my permission.", "I reported it to my bank."])
    q = follow_up_questions("Someone took Rs 9,000 from my account without my permission. I reported it to my bank.", g, 1)
    ok &= check("reported but timing unknown -> asks only the timing", "How long after the debit" in q
                and "or not yet" not in q, q)
    ok &= check("a model question about a known fact is filtered",
                asks_known("How soon did you report the transaction to your bank?", f[1])
                and asks_known("Did you share any OTP or PIN?", f[1]))
    ok &= check("a model question about an open fact is kept", not asks_known("Did you share your CVV?", f[1])
                and not asks_known("When did this happen?", f[1]))

    # 2. the kind of fraud never flips to OTP phishing / collect-request trick
    for i in range(1, 6):
        convo = " ".join(TURNS[:i])
        ok &= check(f"T{i}: scenario stays an unauthorised debit", detect_scenario(convo, f[i - 1]) == "unauthorised_debit",
                    detect_scenario(convo, f[i - 1]))
    ok &= check("a real OTP scam is still recognised", detect_scenario("A caller from customer care asked for my OTP and I "
                                                                       "shared it", {}) == "otp_vishing")

    # 3. contradiction filter
    ok &= check("'since you shared your OTP' contradicts the case", contradicts("Since you shared your OTP, ...", f[3]))
    ok &= check("the bank's claim is not a contradiction", not contradicts("The bank says your PIN was used.", f[3]))

    # 4. the letter text: facts only, no questions
    st = incident_statement(f[4])
    ok &= check("letter: no question copied in", "?" not in st and "eligible" not in st.lower() and "what should" not in st.lower(), st)
    ok &= check("letter: all confirmed facts present", all(x in st for x in ["Rs 15,000", "through UPI", "without my permission",
                "did not share any OTP or PIN", "within 2 hours", "authenticated using my UPI PIN"]), st)
    ok &= check("letter: unknown details stay placeholders", "[DD/MM/YYYY]" in st and "[time]" in st, st)

    # 5. the whole conversation through the real dispatcher, with a model that makes the reported mistakes
    from app.routers.ask import AskRequest, _answer
    real_chat, real_search = llm.chat, agent.search
    agent.search = lambda q, k=4, category=None: [dict(HIT)]
    seen = {}
    llm.chat = bad_model(seen)
    history = []
    for i, msg in enumerate(TURNS, 1):
        seen.clear()
        r = _answer(AskRequest(message=msg, history=history))
        a, facts = r["answer"], r.get("facts") or {}
        letters = " ".join(t["text"] for t in (r.get("guide") or {}).get("templates", []))
        ok &= check(f"T{i}: answer never says the user shared an OTP/PIN",
                    not re.search(r"you shared|because you shared|since you shared|your negligence", a, re.I), a)
        g = r.get("guide") or {}
        shown = sorted(k for k in ("explanation", "steps", "contacts", "documents", "key_info", "templates") if g.get(k))
        if i == 1:
            ok &= check("T1: first message gets the full unauthorised-transaction guide",
                        g.get("scenario") == "unauthorised_debit" and len(shown) == 6, shown)
        if i in (2, 3):
            ok &= check(f"T{i}: plain follow-up -> just the answer, no guide blocks or letters repeated",
                        r.get("guide") is None and r["steps"] == [], shown)
        ok &= check(f"T{i}: no user question pasted into any letter", "?" not in letters.replace("[Number, if any]", ""),
                    re.findall(r"[^.\n]*\?", letters)[:2])
        if i >= 2:
            ok &= check(f"T{i}: model's 'shared OTP: yes' overridden by the user's 'no'", facts.get("shared_credentials") == "no",
                        facts.get("shared_credentials"))
            if i < 5:   # (the draft reply lists the facts that went into the letter on purpose)
                ok &= check(f"T{i}: the whole case is not restated again", "Rs 15,000 was debited from your account" not in a, a[:200])
        if i == 2:
            ok &= check("T2: notes only the new facts", "**Noted from your message:**" in a
                        and "did not share any OTP or PIN" in a and "within 2 hours" in a, a[:300])
        if i == 3:
            ok &= check("T3: does not re-note facts or repeat 'where you stand' from turn 2",
                        "did not share any OTP" not in a and "**Where you stand now:**" not in a
                        and "collect request" in a, a[:300])
            # the curated fallback (model wording rejected): nothing new follows -> say so, do not repeat the list
            prev = (" ".join(TURNS[:2]), extract_facts(TURNS[:2]))
            ex = situation_explanation(" ".join(TURNS[:3]), extract_facts(TURNS[:3]), ["You did not approve any collect "
                                       "request or payment."], prev)
            ok &= check("T3 fallback: 'does not change what I explained earlier' + one key point, no repeated list",
                        "does not change what I explained earlier" in ex and ex.count("\n- ") == 2
                        and "within 3 working days" not in ex, ex)
        if i >= 2:
            ok &= check(f"T{i}: never re-asks bank timing or OTP/PIN", not re.search(
                r"how soon|how long after|\bOTP\b|\bPIN\b", r.get("follow_up_question") or ""), r.get("follow_up_question"))
        if i in (2, 3, 4):
            ok &= check(f"T{i}: the model was given the confirmed facts", "FACTS ALREADY CONFIRMED" in seen.get("understand", ""))
            ok &= check(f"T{i}: ...and the still-unknown ones", "STILL UNKNOWN" in seen.get("understand", ""))
            ok &= check(f"T{i}: contradicting claim removed, sourced rule kept", "negligence" not in a and "zero liability" in a, a)
        if i == 4:
            ok &= check("T4: answer shows the bank's claim as a claim", "That is the bank's claim" in a, a)
            ok &= check("T4: answer explains the bank must prove liability (RBI para 12)", "burden of proving" in a, a)
            ok &= check("T4: 'what should I do now' -> steps and contacts only, no letters or fraud explainer",
                        shown == ["contacts", "steps"] and r["steps"], shown)
            full = build_guide(" ".join(TURNS[:4]), facts, latest=TURNS[3])
            ok &= check("T4: bank letter (when asked for) asks how it was authenticated",
                        "how it was authenticated" in " ".join(t["text"] for t in full["templates"]))
        if i == 5:
            ok &= check("T5: draft answered without the model", not seen and r["mode"] == "guide_only", r["mode"])
            ok &= check("T5: only the letters are attached", shown == ["templates"], shown)
            first = r["guide"]["templates"][0]
            ok &= check("T5: the bank letter comes first", first["title"].startswith("Letter to your bank"), first["title"])
            ok &= check("T5: bank letter has the facts and the amount", "Rs 15,000" in first["text"]
                        and "within 2 hours" in first["text"] and "Amount: Rs 15,000" in first["text"], first["text"])
            ok &= check("T5: letter does not claim a 1930 report the user never mentioned",
                        "I have also reported this on 1930" not in first["text"].replace("[If done: I have also", ""))
        history += [{"role": "user", "text": msg}, {"role": "assistant", "text": a}]   # pydantic turns these into ChatTurns
    llm.chat, agent.search = real_chat, real_search
    print("\nALL PASSED" if ok else "\nSOME CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
