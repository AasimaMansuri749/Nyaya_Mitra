"""Step 5 - measure retrieval quality BEFORE adding any LLM.

    python -m rag.retrieve_test            # run all questions
    python -m rag.retrieve_test -v         # also print the top hits for every question

For each question we list which documents SHOULD appear (`expect`). A question is a
"hit@k" if any expected document/section is in the top k results. Substrings are matched
against "<doc_id>:<section>", e.g. "bns_2023:318" or just "rbi_customer".

Questions marked gap=True ask about things we do NOT have documents for yet
(RBI digital lending rules, NPCI dispute process). They are reported separately: a low
score there means "collect that document", not "the pipeline is broken".
"""
import argparse
import sys

from . import config
from .retrieve import search

BANK, UPI, LOAN = "banking_fraud", "upi_fraud", "loan_fraud"

# (question, category, expected-substrings, gap?)
QUESTIONS = [
    # ---- banking fraud ----
    ("Money was debited from my account without my OTP. Who is liable?", BANK, ["rbi_customer"], False),
    ("How many days do I have to report an unauthorised transaction to get zero liability?", BANK, ["rbi_customer"], False),
    ("What is the maximum liability of a customer in a third party breach?", BANK, ["rbi_customer"], False),
    ("What is the punishment for identity theft under the IT Act?", BANK, ["it_act_extract:66C"], False),
    ("Punishment for cheating by personation using a computer resource", BANK, ["it_act_extract:66D"], False),
    ("What is cheating under the Bharatiya Nyaya Sanhita?", BANK, ["bns_2023:318"], False),
    ("What does the law say about cheating by pretending to be another person?", BANK, ["bns_2023:319", "it_act_extract:66D"], False),
    ("What is forgery of an electronic record?", BANK, ["bns_2023:336", "bns_2023:340"], False),
    ("Can my bank mark my account as fraud without giving me a hearing?", BANK, ["case_sbi_pallabh", "rbi_fraud_risk"], False),
    ("My money went to a mule account. How do I get it back after reporting?", BANK, ["ncrp_cfcfrms"], False),
    ("How do I report a financial cyber fraud and what is the helpline number?", BANK, ["ncrp_cfcfrms", "pib_misleading"], False),
    ("How do I complain to the Banking Ombudsman about my bank?", BANK, ["case_jaiprakash", "rbi_annual", "ncrp"], False),
    ("What are the RBI rules for credit card issuers about unauthorised charges?", BANK, ["rbi_card_directions"], False),
    ("What are Fraud Monitoring Returns that banks file with RBI?", BANK, ["rbi_fmr", "rbi_fraud_risk"], False),
    ("What are early warning signals and red flagged accounts for banks?", BANK, ["rbi_fraud_risk"], False),
    ("Consumer commission case about bank liability for debit card fraud", BANK, ["case_hdfc", "case_manvir", "case_hare"], False),
    ("A fraudster swapped my SIM and emptied my account", BANK, ["synthetic", "paper_", "law_"], False),
    ("A caller made me install a screen sharing app and my account was drained", BANK, ["synthetic", "paper_", "law_"], False),
    ("How much money was lost to bank fraud in India last year?", BANK, ["rbi_annual"], False),
    ("I invested in a crypto scheme and lost 10 lakh. Can money be recovered?", BANK, ["case_crypto", "ncrp"], False),
    # ---- UPI fraud ----
    ("An unauthorised UPI transaction happened. Am I entitled to zero liability?", UPI, ["rbi_customer"], False),
    ("I lost money in a UPI scam. How can I freeze the money quickly?", UPI, ["ncrp_cfcfrms", "pib_misleading"], False),
    ("A fraudster got my UPI PIN by pretending to be bank staff on a call", UPI, ["synthetic", "paper_", "law_", "rbi_customer"], False),
    ("I sent UPI money to the wrong person by mistake. Can I get it back?", UPI, ["ncrp", "rbi_customer", "law_"], True),
    ("Fake UPI collect request or QR code scam", UPI, ["law_", "paper_", "synthetic", "ncrp"], True),
    ("What is the NPCI procedure for a UPI transaction dispute or chargeback?", UPI, ["npci"], True),
    # ---- loan fraud ----
    ("An instant loan app is harassing me and threatening to share morphed photos", LOAN, ["pib_misleading", "bns_2023:351"], False),
    ("Someone took a loan in my name using my Aadhaar and PAN", LOAN, ["it_act_extract:66C", "bns_2023:319", "cases_kyc"], False),
    ("A fake loan app is stealing my contacts and phone data", LOAN, ["pib_misleading", "it_act_extract:43"], False),
    ("Bank loan sanctioned using forged documents and fake collateral", LOAN, ["cases_kyc", "bns_2023:336", "rbi_fraud_risk"], False),
    ("They asked for a processing fee to approve my loan and then disappeared", LOAN, ["bns_2023:318", "pib_misleading"], True),
    ("What are RBI rules for digital lending apps and recovery agents?", LOAN, ["digital_lending"], True),
    # ---- Hinglish ----
    ("mere account se bina OTP ke paise kat gaye, bank ki zimmedari hai?", BANK, ["rbi_customer"], False),
    ("loan app wale dhamki de rahe hain aur photo viral karne ko bol rahe hain", LOAN, ["pib_misleading", "bns_2023:351"], False),
]


def _key(h):
    return f"{h['doc_id']}:{h['section']}"


def _is_hit(hits, expect):
    return any(tok in _key(h) for h in hits for tok in expect)


def run(mode, k, show):
    """Run every question in one search mode; return (stats, by_category)."""
    totals = {"normal": [0, 0, 0], "gap": [0, 0, 0]}      # n, hit@3, hit@k
    by_cat = {}
    for q, cat, expect, gap in QUESTIONS:
        hits = search(q, k=k, category=cat, mode=mode)
        h3, hk = _is_hit(hits[:3], expect), _is_hit(hits, expect)
        t = totals["gap" if gap else "normal"]
        t[0] += 1; t[1] += h3; t[2] += hk
        if not gap:
            c = by_cat.setdefault(cat, [0, 0]); c[0] += 1; c[1] += hk
        if show:
            print(f"[{'OK  ' if hk else 'MISS'}] {'(gap) ' if gap else ''}{q[:78]}")
            if show == 2 or not hk:
                for h in hits[:3]:
                    print(f"        {h['score']:.3f}  {_key(h):<42} {h['text'].splitlines()[-1][:70]}")
    return totals, by_cat


def summary(mode, k, totals, by_cat):
    n, h3, hk = totals["normal"]
    cats = "  ".join(f"{c.replace('_fraud','')} {ch}/{cn}" for c, (cn, ch) in by_cat.items())
    gn, _, gk = totals["gap"]
    print(f"{mode:<8} hit@3 {h3}/{n} ({h3/n:.0%})   hit@{k} {hk}/{n} ({hk/n:.0%})   [{cats}]   gap-questions {gk}/{gn}")


def main(verbose, k, mode):
    modes = ["vector", "hybrid"] if mode == "both" else [mode]
    results = {}
    for m in modes:
        show = (2 if verbose else 1) if m == modes[-1] else 0     # print details for the last mode only
        results[m] = run(m, k, show)
    print(f"\n=== {len(QUESTIONS)} questions, model {config.EMBED_MODEL}, k={k} ===")
    for m in modes:
        summary(m, k, *results[m])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("-k", type=int, default=5)
    ap.add_argument("--mode", choices=["vector", "hybrid", "both"], default="both")
    a = ap.parse_args()
    main(a.verbose, a.k, a.mode)
