"""Try the search yourself: type a question, see which documents the system finds.

    python -m rag.try_it                                  # interactive: type questions, Ctrl+C to quit
    python -m rag.try_it "money debited without my OTP"   # one question
    python -m rag.try_it "loan app threats" --category loan_fraud -k 3
    python -m rag.try_it "what is cheating" --mode vector # compare with meaning-only search

Shows for each result: rank, similarity score, the citation, and the text the LLM would be given.
"""
import argparse
import sys
import textwrap
import warnings

warnings.filterwarnings("ignore")

from .retrieve import citation, search          # noqa: E402  (after warnings are silenced)


def show(question, k, category, mode):
    hits = search(question, k=k, category=category, mode=mode)
    print(f"\nQuestion: {question}   [{mode}, top {k}{', ' + category if category else ''}]")
    for rank, h in enumerate(hits, 1):
        body = h["text"].split("\n", 1)[-1].replace("\n", " ")
        print(f"\n {rank}. score {h['score']:.3f}  |  tier {h['tier']}  |  {h['source_type']}")
        print(f"    SOURCE: {citation(h)}")
        print(textwrap.fill(body[:420] + ("..." if len(body) > 420 else ""), 100,
                            initial_indent="    ", subsequent_indent="    "))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("question", nargs="?")
    ap.add_argument("-k", type=int, default=5)
    ap.add_argument("--category", choices=["banking_fraud", "upi_fraud", "loan_fraud"])
    ap.add_argument("--mode", choices=["hybrid", "vector"], default="hybrid")
    a = ap.parse_args()
    if a.question:
        show(a.question, a.k, a.category, a.mode)
    else:
        print("Type a question (English or Hinglish). Ctrl+C to quit.")
        try:
            while True:
                q = input("\n> ").strip()
                if q:
                    show(q, a.k, a.category, a.mode)
        except (KeyboardInterrupt, EOFError):
            print("\nbye")
