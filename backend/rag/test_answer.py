"""Tests the answer pipeline WITHOUT a real LLM, by swapping in a fake one.

    python -m rag.test_answer

Checks the safety behaviour that matters in a legal app:
  1. a normal grounded answer is passed through with citations built from the retrieved sources
  2. a sentence citing a section number that is NOT in the sources is removed (no invented law)
  3. "answerable: false" becomes an honest "I can't answer this" plus the helpline
  4. garbage model output and a missing/stopped LLM degrade to "retrieval_only", never a crash
"""
import json
import sys

from . import llm
from .answer import answer_question

REAL_CHAT = llm.chat
Q = "I got a call, shared my OTP and money was debited from my account. What are my rights?"


def fake(reply):
    """Replace llm.chat. Rewrite calls (no schema) get a canned query; answer calls get `reply`."""
    def chat(messages, schema=None, **kw):
        if schema is None:
            return "unauthorised electronic banking transaction customer liability OTP"
        if isinstance(reply, Exception):
            raise reply
        return reply if isinstance(reply, str) else json.dumps(reply)
    llm.chat = chat


def check(name, cond, detail=""):
    cond = bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  -> {detail}" if detail and not cond else ""))
    return cond


def main():
    ok = True

    fake({"answerable": True, "used_sources": [1, 2],
          "answer": "If you report quickly, your liability may be limited. Your bank must follow RBI rules.",
          "steps": ["Report to your bank at once.", "Call 1930."]})
    r = answer_question(Q)
    ok &= check("grounded answer -> mode llm", r["mode"] == "llm" and r["answerable"], r["mode"])
    ok &= check("citations come from retrieved sources", len(r["citations"]) >= 1 and all(
        {"section", "act", "description"} <= set(c) for c in r["citations"]))
    ok &= check("helpline + disclaimer always present", r["helpline"]["number"] == "1930" and r["disclaimer"])
    ok &= check("rewritten query used for search", "unauthorised" in r["query_used"], r["query_used"])

    fake({"answerable": True, "used_sources": [1],
          "answer": "You are protected under Section 9999 of the Fake Act. Report to your bank quickly.",
          "steps": ["Invoke Section 9999 against the bank.", "Call 1930."]})
    r = answer_question(Q)
    text = r["answer"] + " ".join(r["steps"])
    ok &= check("invented section number removed", "9999" not in text, text[:120])
    ok &= check("valid sentences are kept", "Report to your bank" in r["answer"] and "Call 1930." in r["steps"])
    ok &= check("removal is reported in warnings", any("removed" in w for w in r["warnings"]), str(r["warnings"]))

    fake({"answerable": False, "answer": "", "steps": [], "used_sources": []})
    r = answer_question("What is the capital of France?")
    ok &= check("answerable=false -> no_answer + helpline",
                r["mode"] == "no_answer" and "1930" in r["answer"] and not r["steps"], r["mode"])

    fake("this is not json at all")
    r = answer_question(Q)
    ok &= check("garbage output -> retrieval_only", r["mode"] == "retrieval_only" and r["citations"], r["mode"])

    fake(llm.LLMUnavailable("Cannot reach Ollama"))
    r = answer_question(Q)
    ok &= check("LLM down -> retrieval_only with sources", r["mode"] == "retrieval_only" and r["citations"], r["mode"])

    llm.chat = REAL_CHAT
    print("\nALL PASSED" if ok else "\nSOME CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
