# rag/ - how the code flows

Goal: answer a user's question about **banking / UPI / loan fraud** using ONLY our own legal documents,
and tell the user which document each statement came from.

## Two phases

**A. Build the knowledge base (offline, run once)** - `python -m rag.ingest`

| Stage | File | What happens | Why |
|---|---|---|---|
| Choose files | `manifest.py` | Lists every document with a tier (1 core / 2 supporting / 3 bulk / 0 excluded), categories and source type | One place to control what the bot may use |
| Read | `extract.py` | PDF -> text (PyMuPDF, or `pdftotext` fallback). CSV rows -> one paragraph each | The model can only read text |
| Clean | `clean.py` | Remove page numbers, running headers, print stamps, amendment footnotes; re-join hard-wrapped lines into paragraphs | Noise in the index = noise in answers |
| Chunk | `chunk.py` | Split into ~1200-character pieces that never cross a section boundary, 150-char overlap, header line with title + section, metadata (doc, tier, section, page) | Small focused pieces are retrieved precisely and fit the LLM's context |
| Embed | `embedder.py` | `multilingual-e5-small` turns each chunk into 384 numbers | Search by meaning, works for Hindi/Hinglish |
| Store | `ingest.py` | Saves text + vector + metadata in ChromaDB (`data/chroma`) | Fast similarity search |

**B. Answer a question (online, every request)** - `retrieve.py`

```
question -+-> embed_query() -> ChromaDB nearest chunks (MEANING)   -+
          |                                                         +-> merge with Reciprocal Rank Fusion
          +-> BM25 over chunk text (exact WORDS: "Aadhaar", "318") -+        |
                                                                              v
              filter by category / tier  ->  authority weights (law > case law > papers)
              ->  top-k chunks + citations  ->  [next step: prompt + local LLM]
```

Why hybrid: meaning search finds "money debited without consent" ~ "unauthorised transaction" but can miss the
literal word "cheating" for BNS Section 318; keyword search is the opposite. Measured: 72% -> 86% hit@5.

## Terms (for the presentation)
- **Embedding**: text as a vector; similar meaning = nearby vectors.
- **Cosine similarity**: how close two vectors point (1.0 = same meaning).
- **Top-k**: the k best-matching chunks sent to the LLM as "context".
- **Tier**: priority of a source. Core legal texts are searched first; bulk textbooks only as fallback.
- **Metadata filter**: restrict search to a category (banking/UPI/loan) or tier.
- **Citation**: built from stored metadata (title + section + page), not invented by the LLM.

## Commands

```
python -m rag.extract --tiers 1 2        # PDFs -> data/extracted/*.txt
python -m rag.chunk bns_2023 --section 318   # inspect how a document is chunked
python -m rag.ingest --reset             # build the vector database (first run downloads the embedding model)
python -m rag.retrieve_test -v           # check retrieval quality on 34 test questions
```
Run all of them from the `backend/` folder.
