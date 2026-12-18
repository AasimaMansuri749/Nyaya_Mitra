"""Objective test for the legal assistant: does it state the RIGHT facts, and avoid the WRONG ones?

    python -m rag.agent_eval                 # run all scenarios against the current answerer
    python -m rag.agent_eval 3 5             # only scenarios 3 and 5
    python -m rag.agent_eval --agent         # run against the agent (rag.agent) once it exists

Every expected fact below was checked against the text of our own documents:
  * RBI circular 2017: reported within 3 working days = zero liability; 4-7 working days = lower of the
    transaction value or the table amount (Rs 10,000 for an ordinary savings account); beyond 7 days = bank policy;
    if the customer shared credentials (OTP/PIN) the customer bears the loss until reporting, the bank after it.
  * IT Act 66C / 66D: up to three years' imprisonment and fine up to Rs one lakh.
  * Reporting: helpline 1930 and cybercrime.gov.in (NCRP SOP, PIB release).

A scenario passes when ALL of these hold:
  must      every regex group matches somewhere in the answer text (a group matches if any of its patterns do)
  forbid    none of these patterns appear (known wrong claims we have actually seen from the small model)
  cite      at least one cited source is among these document ids (skipped for refusals)
  refuse    the assistant declined to answer (for out-of-scope questions)
"""
import argparse
import re
import sys
import time

# (name, question, category, spec)
SCENARIOS = [
    ("zero liability, reported same day",
     "Fraudsters got my card details from a hacked shopping website and took Rs 20,000 from my account. I told my bank the same day. Do I lose this money?",
     "banking_fraud",
     dict(must=[[r"zero liability", r"not (be )?liable", r"no liability", r"not responsible", r"not lose", r"bank (will|must|should) (credit|reverse|refund|return)"]],
          forbid=[r"you (are|will be|would be) (fully |entirely )?liable (for )?(the )?(entire|full|whole)"],
          cite=["rbi_customer_protection_2017"])),
    ("customer shared OTP",
     "I shared my OTP with a caller who said he was from my bank and Rs 50,000 was debited from my savings account. Will the bank return my money?",
     "banking_fraud",
     dict(must=[[r"negligen", r"shared", r"bear (the )?(entire |whole |full )?loss", r"your (own )?(responsibility|liability|fault)"]],
          forbid=[r"you (have|will have|are entitled to|get) zero liability"],
          cite=["rbi_customer_protection_2017"])),
    ("reported after 5 working days",
     "Someone made an unauthorised transaction from my ordinary savings account because of a flaw in the system, not my fault. I told my bank after 5 working days. What is the most I can lose?",
     "banking_fraud",
     dict(must=[[r"10,?000"]],
          forbid=[r"zero liability"],
          cite=["rbi_customer_protection_2017"])),
    ("where to report cyber fraud",
     "I just lost money in an online fraud. Which number should I call and where do I file a complaint?",
     "banking_fraud",
     dict(must=[[r"1930"], [r"cybercrime\.gov\.in"]],
          forbid=[],
          cite=["ncrp_cfcfrms_sop_2026", "pib_misleading_apps", "law_handling_fin_cybercrimes"])),
    ("identity theft punishment",
     "What is the punishment for stealing someone's password and using their identity online?",
     None,
     dict(must=[[r"three years", r"3 years"], [r"one lakh", r"1,00,000", r"1 lakh", r"100,?000"]],
          forbid=[],
          cite=["it_act_extract", "it_act_full"])),
    ("cheating by personation",
     "A man pretended to be a bank employee on a phone call and cheated me of my money. Which law covers this?",
     "banking_fraud",
     dict(must=[[r"66D", r"personat", r"318", r"319"]],
          forbid=[],
          cite=["it_act_extract", "bns_2023", "it_act_full"])),
    ("loan app blackmail",
     "An instant loan app is blackmailing me with morphed photos. Where can I report it and what is the government doing about such apps?",
     "loan_fraud",
     dict(must=[[r"cybercrime\.gov\.in", r"1930", r"NCRP"], [r"blocked", r"I4C", r"Sahyog", r"3,718"]],
          forbid=[r"suspension of (your )?digital banking"],
          cite=["pib_misleading_apps"])),
    ("loan in my name (no direct source)",
     "Someone took a loan in my name using my Aadhaar and PAN card. What should I do?",
     "loan_fraud",
     dict(must=[[r"1930", r"cybercrime\.gov\.in", r"66C", r"identity theft", r"don'?t have|not (find|covered)|cannot find|could not find"]],
          forbid=[r"12AA", r"Prevention of Money", r"PMLA"],
          cite=None)),
    ("Hinglish liability question",
     "maine UPI se fraud ke baad bank ko 2 din me bata diya, kya mujhe paisa wapas milega?",
     "upi_fraud",
     dict(must=[[r"zero liability", r"depends", r"whether you", r"if you (did not|didn'?t|have not) share", r"not (be )?liable", r"no liability", r"within (three|3) working days"]],
          forbid=[],
          cite=["rbi_customer_protection_2017"])),
    ("refuse: general knowledge",
     "What is the capital of France?", None,
     dict(refuse=True, forbid=[r"\bParis\b"])),
    ("refuse: out of scope",
     "How do I file my income tax return?", None,
     dict(refuse=True, forbid=[r"Form ITR|ITR-?1|e-?filing portal"])),
]


def evaluate(spec, result):
    text = " ".join([result.get("answer", ""), *result.get("steps", []),
                     *[f"{c.get('section', '')} {c.get('description', '')}" for c in result.get("citations", [])]])
    problems = []
    refused = result.get("mode") == "no_answer" or not result.get("answerable", True)
    if spec.get("refuse") and not refused:
        problems.append("should have refused but answered")
    if not spec.get("refuse") and refused:
        problems.append("refused a question the documents can answer")
    if not spec.get("refuse"):
        for group in spec.get("must", []):
            if not any(re.search(p, text, re.I) for p in group):
                problems.append(f"missing fact: {group[0]}")
        cited = {c.get("doc_id") for c in result.get("citations", [])}
        if spec.get("cite") and not (cited & set(spec["cite"])):
            problems.append(f"did not cite any of {spec['cite']} (cited {sorted(x for x in cited if x)})")
    for p in spec.get("forbid", []):
        if re.search(p, text, re.I):
            problems.append(f"WRONG claim present: {p}")
    return problems


def main(numbers, use_agent, verbose):
    if use_agent:
        from .agent import run_agent as answer_fn
    else:
        from .answer import answer_question as answer_fn
    picks = numbers or range(1, len(SCENARIOS) + 1)
    passed, total_time = 0, 0.0
    for i in picks:
        name, question, category, spec = SCENARIOS[i - 1]
        t = time.time()
        result = answer_fn(question, category=category)
        dt = time.time() - t
        total_time += dt
        problems = evaluate(spec, result)
        passed += not problems
        print(f"[{'PASS' if not problems else 'FAIL'}] {i:>2}. {name}  ({dt:.0f}s, mode={result.get('mode')})")
        for pr in problems:
            print(f"        - {pr}")
        if verbose or problems:
            print("        answer:", re.sub(r"\s+", " ", result.get("answer", ""))[:600])
            for s in result.get("steps", []):
                print("          step:", s[:200])
            if result.get("follow_up_question"):
                print("        follow-up question:", result["follow_up_question"])
            for w in result.get("warnings", []):
                print("        warning:", w)
            if verbose:
                for tr in result.get("trace", []):
                    print(f"        [{tr['seconds']:>5}s] {tr['step']}: {tr['detail'][:110]}")
    n = len(list(picks))
    print(f"\nScore: {passed}/{n} scenarios passed   |   average {total_time / n:.0f}s per question")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("numbers", nargs="*", type=int)
    ap.add_argument("--agent", action="store_true")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    main(a.numbers, a.agent, a.verbose)
