"""Tests the "questions about the app" layer (rag/app_info.py). No AI model, database or network needed.

    python -m rag.test_app_info

Checks that:
  1. questions about the chatbot / website are caught and get the right kind of reply
  2. a fraud case, even one that mentions the app, still goes to the fraud agent (never answered with a feature list)
  3. an off-topic question gets a reply that fits it (not one fixed sentence) and a missing answer is explained
"""
import sys

from .app_info import app_reply, detect_app_intent, no_answer_reply, out_of_scope_reply

ROUTED = {
    "on which topics this AI works": "topics",
    "Which topics do you cover?": "topics",
    "what topics can you help with": "topics",
    "what can you do?": "topics",
    "What can I ask you?": "topics",
    "how can you help me": "topics",
    "what is your scope": "topics",
    "help": "topics",
    "what are you good at": "topics",
    "hi": "greeting",
    "Hello!": "greeting",
    "namaste": "greeting",
    "good morning": "greeting",
    "thanks": "thanks",
    "thank you so much": "thanks",
    "who are you": "who",
    "what are you?": "who",
    "are you a human": "who",
    "what is this website": "about_app",
    "what is Nyaya Mitra?": "about_app",
    "tell me about this web application": "about_app",
    "explain this app": "about_app",
    "what features does this website have": "features",
    "what pages are on this site?": "features",
    "what is in the legal library": "features",
    "how does this website work": "how_to",
    "how do I use this": "how_to",
    "how to use this chatbot": "how_to",
    "is this free?": "trust",
    "is it safe to use": "trust",
    "is this legal advice": "trust",
    "can I trust the answers": "trust",
    "where do you get your information": "trust",
    "what data is this based on": "trust",
    "can I ask in Hindi?": "language",
    "which languages do you support": "language",
    "can you file an FIR for me": "limits",
    "can you get my money back?": "limits",
    "can you read my screenshot": "limits",
    "find me a lawyer near me": "lawyer",
    "I need a lawyer for my case": "lawyer",
    "lawyer finder": "lawyer",
}

# These describe a fraud (or are answers to the agent's follow-up question): the agent must handle them.
NOT_ROUTED = [
    "I shared my OTP with someone claiming to be from my bank",
    "Someone took money from my UPI, what do I do?",
    "I transferred ₹5,000 via UPI to an unknown ID after a fraudulent prize SMS.",
    "An unauthorized loan app is demanding upfront fees and issuing threats.",
    "I deposited ₹15,000 in a work-from-home task scheme and cannot withdraw.",
    "what is zero liability under the RBI rules",
    "what is cheating by personation",
    "how do I report a UPI fraud",
    "how to block my debit card",
    "is a loan app threatening me legal?",
    "2",
    "yes",
    "within 3 days",
    "no I did not share any OTP",
    "I lost money. How does this work, what should I do?",
    "x" * 300,
]

OFF_TOPIC = {
    "what is the capital of France": ("capital", None),
    "my landlord won't return my deposit": ("lawyer", "Lawyers"),
    "my husband beats me": ("181", None),
    "I want to kill myself": ("14416", None),
    "my online order was never delivered": ("1915", None),
}


def check(name, cond, detail=""):
    cond = bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  -> {detail}" if detail and not cond else ""))
    return cond


def main():
    ok = True
    for text, want in ROUTED.items():
        got = detect_app_intent(text)
        ok &= check(f"routes {text!r} -> {want}", got == want, f"got {got}")
    for text in NOT_ROUTED:
        got = detect_app_intent(text)
        ok &= check(f"leaves {text[:60]!r} to the agent", got is None, f"got {got}")

    r = app_reply("topics")
    ok &= check("topics reply names every fraud area", all(w in r["answer"] for w in ("UPI", "Loan", "OTP", "SIM swap")))
    ok &= check("topics reply says what is out of scope", "can't help with" in r["answer"])
    ok &= check("app reply has the full result shape", {"mode", "answer", "steps", "citations", "helpline", "disclaimer",
                                                          "sources", "suggestions", "links"} <= set(r) and r["mode"] == "app_info")
    for intent in ("greeting", "thanks", "topics", "who", "about_app", "features", "how_to", "trust", "language", "limits",
                   "lawyer"):
        a = app_reply(intent)
        ok &= check(f"{intent}: reply is written and links are valid",
                    len(a["answer"]) > 40 and all(l["to"].startswith("/") and l["label"] for l in a["links"]))
    ok &= check("pages are described", all(p in app_reply("features")["answer"] for p in ("Legal Library", "Helplines", "Lawyers")))

    answers = set()
    for q, (word, link) in OFF_TOPIC.items():
        o = out_of_scope_reply(q, facts={"in_scope": False})
        answers.add(o["answer"])
        ok &= check(f"off-topic {q!r} is acknowledged",
                    o["mode"] == "no_answer" and not o["answerable"] and o["answer"].strip(), o["answer"][:80])
        if word not in ("capital", "lawyer"):
            ok &= check(f"  mentions {word}", word in o["answer"], o["answer"][:120])
        if link:
            ok &= check(f"  links to {link}", any(l["label"] == "Find a lawyer" for l in o["links"]))
    ok &= check("off-topic replies are not all the same text", len(answers) == len(OFF_TOPIC))
    ok &= check("a person in distress is not handed a feature list",
                "Here is what I can help with" not in out_of_scope_reply("I want to kill myself")["answer"])

    n = no_answer_reply("You sent money to a fake seller on a marketplace.", "yes")
    ok &= check("no-answer reply uses the user's situation", "fake seller" in n["answer"], n["answer"][:100])
    ok &= check("no-answer reply keeps the 1930 advice when money was lost", "1930" in n["answer"])
    ok &= check("no-answer reply asks for the missing detail", n["follow_up_question"] and n["mode"] == "no_answer")
    ok &= check("no-answer reply skips 1930 when no money was lost", "1930" not in no_answer_reply("Odd SMS.", "no")["answer"])

    print("\nALL PASSED" if ok else "\nSOME CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
