"""Turns text into vectors (embeddings) with a local model.

An embedding is a list of ~384 numbers. Texts with similar MEANING get similar
numbers, so "money debited without my consent" lands near "unauthorised electronic
banking transaction" even though they share no words.

e5 models are trained with prefixes: documents start with "passage: ",
questions with "query: ". Leaving them out noticeably hurts accuracy.
"""
from functools import lru_cache

from . import config


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer     # slow import, so lazy
    return SentenceTransformer(config.EMBED_MODEL)


_IS_E5 = "e5" in config.EMBED_MODEL.lower()      # only e5 models use the prefixes


def embed_passages(texts, batch_size=16):
    texts = [f"passage: {t}" for t in texts] if _IS_E5 else list(texts)
    vecs = _model().encode(texts, batch_size=batch_size,
                           normalize_embeddings=True, show_progress_bar=False)
    return vecs.tolist()


def embed_query(text):
    text = f"query: {text}" if _IS_E5 else text
    return _model().encode([text], normalize_embeddings=True)[0].tolist()
