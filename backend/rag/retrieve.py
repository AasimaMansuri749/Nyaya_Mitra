"""Step 5 - search the knowledge base. This is what /api/ask will call.

    from rag.retrieve import search, citation
    hits = search("money debited without my OTP", k=5, category="upi_fraud")

HYBRID search = two rankers combined:
  1. vector search  - finds chunks with the same MEANING (ChromaDB + embeddings)
  2. keyword search - BM25, finds chunks containing the same WORDS ("Aadhaar", "cheating")
Their rankings are merged with Reciprocal Rank Fusion (RRF): a chunk ranked high by
both rises to the top. Meaning-only search misses exact legal terms; keyword-only search
misses paraphrases; together they cover both.

Each hit: {"text", "score", "doc_id", "doc_title", "source_type", "section", "page", "tier", ...}
`score` is the cosine similarity of the chunk to the question (1.0 = same meaning).
"""
import math
import re
from collections import Counter, defaultdict
from functools import lru_cache

import chromadb
import numpy as np

from . import config
from .embedder import embed_query

RRF_K = 60            # standard RRF constant; larger = flatter weighting of ranks
POOL = 6              # each ranker contributes its top k*POOL candidates

# Authority prior: when a rule and a judgment discussing it both match, show the rule first.
SOURCE_WEIGHT = {"statute": 1.0, "regulation": 1.0, "procedure": 1.0, "govt_release": 1.0,
                 "case_law": 0.85, "case_study": 0.8, "research": 0.7, "textbook": 0.7, "synthetic": 0.5}

STOPWORDS = set("""a an and are as at be been but by can could did do does for from had has have how i if in is it
its me my of on or our so than that the their them then there these they this to was we were what when where which
who whom why will with would you your am not no into about after before over under also any all some such""".split())


@lru_cache(maxsize=1)
def _collection():
    client = chromadb.PersistentClient(path=str(config.CHROMA_DIR))
    return client.get_collection(config.COLLECTION)


# ---------------------------------------------------------------- vector search
def _vector_hits(vec, n, tiers):
    res = _collection().query(query_embeddings=[vec], n_results=n,
                              where={"tier": {"$in": list(tiers)}},
                              include=["documents", "metadatas", "distances"])
    return [{"id": i, "text": d, "score": round(1 - dist, 4), **m}
            for i, d, m, dist in zip(res["ids"][0], res["documents"][0], res["metadatas"][0], res["distances"][0])]


# ---------------------------------------------------------------- keyword search (BM25)
def _tokens(text):
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOPWORDS or len(w) < 2:
            continue
        for suf in ("ing", "ed", "es", "s"):            # tiny stemmer: cheating/cheats/cheated -> cheat
            if w.endswith(suf) and len(w) - len(suf) >= 4:
                w = w[: -len(suf)]
                break
        out.append(w)
    return out


class _BM25:
    """Classic BM25 ranking over every chunk in the database (a few thousand - tiny)."""

    def __init__(self, k1=1.5, b=0.75):
        data = _collection().get(include=["documents", "metadatas"])
        self.ids, self.docs, self.metas = data["ids"], data["documents"], data["metadatas"]
        self.k1, self.b = k1, b
        self.postings = defaultdict(list)                # term -> [(doc index, term frequency)]
        self.lengths = []
        for i, doc in enumerate(self.docs):
            tf = Counter(_tokens(doc))
            self.lengths.append(sum(tf.values()))
            for term, c in tf.items():
                self.postings[term].append((i, c))
        self.avg = sum(self.lengths) / max(1, len(self.lengths))
        self.n = len(self.docs)

    def top(self, query, n, tiers):
        scores = defaultdict(float)
        for term in set(_tokens(query)):
            plist = self.postings.get(term)
            if not plist:
                continue
            idf = math.log(1 + (self.n - len(plist) + 0.5) / (len(plist) + 0.5))
            for i, tf in plist:
                norm = tf + self.k1 * (1 - self.b + self.b * self.lengths[i] / self.avg)
                scores[i] += idf * tf * (self.k1 + 1) / norm
        ranked = sorted(scores, key=scores.get, reverse=True)
        ranked = [i for i in ranked if self.metas[i]["tier"] in tiers][:n]
        return [{"id": self.ids[i], "text": self.docs[i], "score": None, **self.metas[i]} for i in ranked]


@lru_cache(maxsize=1)
def _bm25():
    return _BM25()


# ---------------------------------------------------------------- public API
def _in_category(hit, category):
    cats = hit["categories"].split(",")
    return category in cats or "general" in cats


def _fill_scores(hits, vec):
    """Keyword-only hits have no cosine score yet; compute it from the stored embeddings."""
    missing = [h for h in hits if h["score"] is None]
    if missing:
        got = _collection().get(ids=[h["id"] for h in missing], include=["embeddings"])
        for h, emb in zip(missing, got["embeddings"]):
            h["score"] = round(float(np.dot(vec, emb)), 4)


def search(query, k=config.TOP_K, category=None, tiers=(1, 2), mode="hybrid", fallback_below=None):
    """Top-k chunks for a question.

    category        "banking_fraud" | "upi_fraud" | "loan_fraud": keep chunks from documents tagged for
                    it (documents tagged "general" always stay eligible)
    tiers           which document tiers to search (3 = bulk background texts)
    mode            "hybrid" (default) | "vector" (meaning only)
    fallback_below  if the best vector score is under this, also search tier 3 and merge
    """
    vec = embed_query(query)
    pool = k * POOL
    vector = _vector_hits(vec, pool, tiers)
    rankings = [vector]
    if mode == "hybrid":
        rankings.append(_bm25().top(query, pool, tiers))
    if category:
        rankings = [[h for h in r if _in_category(h, category)] for r in rankings]

    fused, by_id = defaultdict(float), {}
    for ranking in rankings:
        for rank, h in enumerate(ranking, 1):
            fused[h["id"]] += SOURCE_WEIGHT.get(h["source_type"], 0.7) / (RRF_K + rank)
            by_id.setdefault(h["id"], h)
    hits = [by_id[i] for i in sorted(fused, key=fused.get, reverse=True)[:k]]

    if fallback_below is not None and (not hits or max(h["score"] or 0 for h in hits) < fallback_below):
        extra = _vector_hits(vec, k, (3,))
        hits = (hits + extra)[: k + 2]
    _fill_scores(hits, vec)
    return hits


def citation(hit):
    """Human-readable source label, e.g. 'Bharatiya Nyaya Sanhita, 2023, Section 318 (Cheating) [p.95]'."""
    label = hit["doc_title"]
    if hit.get("section"):
        label += f", Section {hit['section']} ({hit['section_title']})"
    elif hit.get("section_title"):
        label += f", {hit['section_title']}"
    return f"{label} [p.{hit['page']}]"
