"""Run real questions through the FULL pipeline (search + local LLM) and show what the user would see.

    python -m rag.demo_check                 # all questions
    python -m rag.demo_check 1 2 4           # only questions 1, 2 and 4
    python -m rag.demo_check --no-rewrite    # compare without the legal-terms rewrite step

For each question it prints: mode, time taken, the answer, the steps, the citations, and any
safety warnings (e.g. a sentence removed because it cited a section that is not in the sources).
Needs Ollama running with the model pulled:  ollama pull qwen2.5:3b
"""
import argparse
import sys
import time

from . import config, llm
from .answer import answer_question

QUESTIONS = [
    ("Someone called pretending to be from my bank, I shared my OTP and money was debited. What are my rights?", None),
    ("Money was debited from my account without my OTP. Who is liable?", "banking_fraud"),
    ("I sent money by UPI to a fraudster. How do I try to get it back?", "upi_fraud"),
    ("An instant loan app is threatening to send morphed photos to my contacts. What can I do?", "loan_fraud"),
    ("Someone took a loan in my name using my Aadhaar and PAN.", "loan_fraud"),
    ("What is the punishment for cheating by pretending to be someone else online?", None),
    ("mere account se bina OTP ke paise kat gaye, bank ki zimmedari hai?", "banking_fraud"),
    ("What is the capital of France?", None),          # out of scope: should refuse honestly
]


def main(only, rewrite):
    if not llm.is_available():
        sys.exit(f"Model '{config.LLM_MODEL}' is not available in Ollama. Run: ollama pull {config.LLM_MODEL}")
    numbers = only or range(1, len(QUESTIONS) + 1)
    for i in numbers:
        q, cat = QUESTIONS[i - 1]
        t = time.time()
        r = answer_question(q, category=cat, rewrite=rewrite)
        print(f"\n{'=' * 100}\nQ{i}: {q}\n    [{r['mode']}]  {time.time() - t:.0f}s   search query: {r['query_used'][:110]}")
        print(f"\nANSWER: {r['answer']}")
        for n, s in enumerate(r["steps"], 1):
            print(f"  {n}. {s}")
        for c in r["citations"]:
            print(f"  [source] {c['section']} | {c['act']}")
        for w in r["warnings"]:
            print(f"  [warning] {w}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("only", nargs="*", type=int, help="question numbers to run (default: all)")
    ap.add_argument("--no-rewrite", action="store_true")
    a = ap.parse_args()
    main(a.only, rewrite=False if a.no_rewrite else None)
