"""Step 4 - build the knowledge base: extract -> clean -> chunk -> embed -> store.

    python -m rag.ingest                    # tiers 1 and 2 (recommended first run)
    python -m rag.ingest --tiers 1 2 3      # include the bulk background documents
    python -m rag.ingest --reset            # wipe the database first
    python -m rag.ingest --only rbi_2017_liability_tables   # add/refresh a single document

Re-running is safe: chunk ids are stable, so existing chunks are overwritten (upsert).
Run it again whenever a document in manifest.py changes.
"""
import argparse
import sys
import time

import chromadb

from . import config
from .chunk import chunk_entry
from .embedder import embed_passages
from .extract import extract_one, source_path
from .manifest import active

BATCH = 64


def get_collection(reset=False):
    client = chromadb.PersistentClient(path=str(config.CHROMA_DIR))
    if reset:
        try:
            client.delete_collection(config.COLLECTION)
        except Exception:
            pass
    # cosine distance: 0 = identical meaning, bigger = less similar
    return client.get_or_create_collection(config.COLLECTION, metadata={"hnsw:space": "cosine"})


def load_text(entry):
    """Use the extracted file if present, otherwise extract now."""
    cached = config.EXTRACTED_DIR / f"{entry['id']}.txt"
    if cached.exists():
        return cached.read_text(encoding="utf-8")
    config.EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)
    text = extract_one(entry)
    cached.write_text(text, encoding="utf-8")
    return text


def main(tiers, reset, only=None):
    col = get_collection(reset)
    entries = [e for e in active(tiers) if source_path(e).exists() and (not only or e['id'] in only)]
    print(f"Indexing {len(entries)} documents (tiers {tiers}) into '{config.COLLECTION}'")
    start, total = time.time(), 0
    for e in entries:
        chunks = chunk_entry(e, load_text(e))
        for i in range(0, len(chunks), BATCH):
            part = chunks[i:i + BATCH]
            col.upsert(ids=[c["id"] for c in part],
                       documents=[c["text"] for c in part],
                       metadatas=[c["metadata"] for c in part],
                       embeddings=embed_passages([c["text"] for c in part]))
        total += len(chunks)
        print(f"  {e['id']:<36}{len(chunks):>5} chunks   [{total} total, {time.time()-start:.0f}s]", flush=True)
    print(f"Done. {col.count()} chunks in database ({config.CHROMA_DIR})")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--tiers", type=int, nargs="+", default=[1, 2])
    ap.add_argument("--reset", action="store_true")
    ap.add_argument("--only", nargs="+", help="re-index just these document ids (fast)")
    a = ap.parse_args()
    main(a.tiers, a.reset, a.only)
