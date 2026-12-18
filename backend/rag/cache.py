"""Ready-made answers for the suggestion chips on the Ask Nyaya page, so the most common demo questions are instant.

    python -m rag.cache              # generate cached_answers.json with the real agent, then READ it before using it

Only a first message (no chat history) that exactly matches a chip is served from the cache. Anything else goes
through the agent. Rebuild after changing the documents, the prompts or the model - the file is a snapshot.
Set NYAY_CACHE=0 to turn the cache off.
"""
import json
import re
import sys

from . import config

CACHE_FILE = config.RAG_DIR / "cached_answers.json"

# Keep in sync with the four fraud chips in CATEGORY_CARDS in src/pages/AskNyaya.jsx. (Its two app-question chips,
# "What can you help with?" and "How does this work?", are answered directly by rag/app_info.py and need no cache.)
CHIP_QUESTIONS = [
    "I transferred ₹5,000 via UPI to an unknown ID after a fraudulent prize SMS.",
    "I shared an OTP with someone claiming to be an official bank representative.",
    "An unauthorized loan app is demanding upfront fees and issuing threats.",
    "I deposited ₹15,000 in a work-from-home task scheme and cannot withdraw.",
]


def _key(question):
    return re.sub(r"\s+", " ", question).strip().lower()


def _load():
    try:
        return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def get(question, category=None, history=None):
    """The stored answer for a chip question, or None."""
    if not config.USE_CACHE or history or category:
        return None
    entry = _load().get(_key(question))
    return dict(entry, cached=True) if entry else None


def build():
    from .agent import run_agent
    out = {}
    for q in CHIP_QUESTIONS:
        print(f"\n>> {q}", flush=True)
        r = run_agent(q)
        print(f"   mode={r['mode']} citations={len(r['citations'])} warnings={r['warnings']}")
        if r["mode"] != "llm" or not r["answerable"]:
            print("   NOT cached (no confident answer)")
            continue
        out[_key(q)] = r
    CACHE_FILE.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved {len(out)}/{len(CHIP_QUESTIONS)} answers to {CACHE_FILE}. Read them before demoing.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    build()
