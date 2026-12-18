"""All prompt text in one place, so it is easy to read, explain and tune."""
from . import config

# ---- 1. answer prompt -----------------------------------------------------------------------
SYSTEM = """You are NyayMitra, an assistant that explains Indian law and RBI rules on banking fraud, UPI fraud and loan fraud to ordinary citizens.

STRICT RULES
1. Use ONLY the numbered SOURCES in the user message. Do not use outside knowledge.
2. Never mention a law section number, amount, time limit or phone number unless it appears in the SOURCES.
3. If the SOURCES do not contain enough to answer the question, set "answerable" to false and leave "steps" empty. Do not guess.
4. Write simple, calm language a non-lawyer understands. ALWAYS reply in plain English, even if the question is in Hindi or Hinglish (Hindi written in English letters). Do not mix in Hindi words.
5. "answer": 2 to 4 short sentences that directly answer the question. "steps": 2 to 5 short, concrete actions taken from the SOURCES. Do NOT add generic advice that is not in the SOURCES.
6. Rules in RBI circulars, statutes and official procedures come first. Court judgments describe one past case: use them only as supporting examples, never as the general rule, and say "in one court case" when you do.
7. "used_sources": the numbers of the SOURCES you relied on.
8. You give legal information, not legal advice."""

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "answerable": {"type": "boolean"},
        "answer": {"type": "string"},
        
        "steps": {"type": "array", "items": {"type": "string"}},
        "used_sources": {"type": "array", "items": {"type": "integer"}},
    },
    "required": ["answerable", "answer", "steps", "used_sources"],
}


def build_context(hits, citation):
    """Number the retrieved chunks so the model can say which ones it used."""
    blocks = []
    for i, h in enumerate(hits, 1):
        body = h["text"].split("\n", 1)[-1].strip()[: config.CONTEXT_CHARS]
        blocks.append(f"[{i}] {citation(h)}\n{body}")
    return "\n\n".join(blocks)


def answer_messages(question, context):
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"SOURCES\n{context}\n\nQUESTION\n{question}"},
    ]


# ---- 2. query rewrite prompt ----------------------------------------------------------------
REWRITE_SYSTEM = """You turn a citizen's question into a short English search query for a database of Indian laws, RBI circulars and court judgments.
Use the formal terms those documents use, for example: "unauthorised electronic banking transaction", "customer liability", "zero liability", "cheating by personation", "identity theft", "forgery of electronic record", "criminal intimidation", "digital lending app", "freezing of funds", "natural justice, opportunity of being heard".
Use only terms that match what the user actually described. Never add products, documents or facts the user did not mention. Output ONLY the query, at most 25 words, no explanation."""


def rewrite_messages(question):
    return [{"role": "system", "content": REWRITE_SYSTEM}, {"role": "user", "content": question}]
