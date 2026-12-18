# Nyay Mitra RAG: What Runs When, What Is Stored Where, and Faculty Q&A

Companion to `Nyay_Mitra_RAG_Code_Walkthrough.md`. That file goes line by line through the code. This one answers the questions faculty usually ask and the ones you will otherwise stumble on:

- Does it read the documents every time, or once?
- How does it choose which document to use?
- Where is everything stored (text, vectors, model, chat, login token)?
- What does "token" mean here? (It means three different things.)

Every fact below was checked against the code and the live database on this machine. File names are in `backend/rag/` unless stated.

---

## 1. The answer to "does it read the documents every time?"

**No. The documents are read, cleaned, cut up and turned into numbers once, in advance. A question only searches the stored result.**

There are two phases. Say this sentence in the viva:

> "Phase A (ingest) runs once per document change and builds a searchable database. Phase B (answering) runs on every question and never opens a PDF; it only searches the database and calls the local model."

| | Phase A: Build the knowledge base | Phase B: Answer a question |
|---|---|---|
| **When** | Once, by hand: `python -m rag.ingest`. Again only when a document is added or changed | Every question |
| **Reads the PDFs?** | Yes | **Never.** PDFs are not touched |
| **Uses the embedding model?** | Yes, on all ~1,787 chunks | Yes, but only on the question text (one short sentence) |
| **Uses the LLM?** | No | Yes, 3 calls |
| **Takes** | Minutes (one-time) | 40 to 75 seconds on our CPU-only laptop |
| **Output** | Files on disk (section 4) | The answer shown to the user |

**Why do it this way?** Reading and embedding 36 documents takes minutes. If we did that per question, every answer would take minutes longer. Doing it once and searching a prepared index takes milliseconds. This is the whole point of the "R" in RAG.

### What is loaded into memory when the server starts

`backend/main.py` runs `_warm_up_rag()` in a background thread at startup:

1. `search("warm up", k=1)` forces three things to load **once** and stay in RAM:
   - the **embedding model** (`intfloat/multilingual-e5-small`), cached by `@lru_cache` in `embedder.py`
   - the **ChromaDB collection** handle, cached in `retrieve.py:_collection()`
   - the **BM25 keyword index**, built in RAM from the stored chunk texts by `retrieve.py:_bm25()` (also `@lru_cache`). It is **not saved to disk**; it is rebuilt from ChromaDB in a second or two on each server start
2. `llm.warm_up()` sends a 1-token message so Ollama loads the **LLM** (`qwen2.5:3b`) into RAM. `keep_alive = "30m"` keeps it there for 30 minutes after the last use, so a question does not pay the ~45 s load.

After that, each question reuses all of this. Nothing is reloaded.

---

## 2. Phase A, file by file: building the knowledge base

Order of the pipeline: `manifest` -> `extract` -> `clean` -> `chunk` -> `embedder` -> `ingest`.

| File | What it does | Why it exists |
|---|---|---|
| `config.py` | Every setting in one place: paths, embedding model name, chunk size (1,200 chars), overlap (150), `TOP_K`, LLM name, timeouts, feature switches (`NYAY_AGENT`, `NYAY_VERIFY`, `NYAY_CACHE`) | Change a number here, never hunt through the code. Environment variables override it for another machine |
| `manifest.py` | The list of source documents. For each: `id`, file path, title, `source_type` (statute, regulation, case_law, ...), `tier` (1, 2, 3, or 0 = excluded), `categories` (banking_fraud, upi_fraud, loan_fraud, general) | The one place that decides **what the bot is allowed to know**. A document not listed here can never appear in an answer |
| `extract.py` | PDF, TXT, CSV, XLSX to plain text. Uses PyMuPDF (or `pdftotext`). Pages are separated by a form-feed so we can later say which page a chunk came from | The rest of the pipeline works on text only. Output cached at `data/extracted/<id>.txt` so PDFs are not re-read |
| `clean.py` | Removes headers, footers, page numbers, rebuilds broken lines into paragraphs | PDF text is messy. Noise in the chunks becomes noise in the answers |
| `chunk.py` | Cuts each document into ~1,200-character pieces (about 300 tokens) with 150 characters of overlap. **Never crosses a section boundary** (Section 318 never mixes with 319). Each chunk starts with a header like `Bharatiya Nyaya Sanhita, 2023 \| Section 318: Cheating` and carries metadata: document, tier, categories, section, page | A whole law is too long to give a small model; a good chunk is one idea with its label attached. The header makes the embedding "know" where the text came from and lets us cite it |
| `embedder.py` | Turns text into a list of 384 numbers using `multilingual-e5-small`. Uses the `passage:` prefix for documents and `query:` for questions (the e5 models are trained that way) | Numbers let the computer compare **meaning**, not just words. Multilingual so Hindi and Hinglish questions also work. Runs on CPU |
| `ingest.py` | For each document: load text, chunk, embed, `upsert` into ChromaDB in batches of 64 | Writes the permanent database. Chunk ids are stable (`bns_2023:00021`) so re-running overwrites instead of duplicating |

Result of the last build (checked live): **36 documents, 1,787 chunks, 384 numbers per chunk.**

| Tier | Chunks | Meaning |
|---|---|---|
| 1 | 695 | Core: statutes, RBI rules, procedures. Always searched |
| 2 | 801 | Supporting: case law, research papers, books. Searched by default |
| 3 | 291 | Bulk background texts. Stored, but **the live agent does not search them** (see section 6, question 12) |

---

## 3. Phase B, file by file: answering a question

| File | What it does | Why it exists |
|---|---|---|
| `retrieve.py` | **Hybrid search**: vector search (meaning, via ChromaDB) + BM25 keyword search (exact words, hand-written, in RAM), merged with Reciprocal Rank Fusion. Applies the category filter and an authority weight (statute 1.0, regulation 1.0, case law 0.85, research 0.7, synthetic 0.5). `citation()` builds the source label from stored metadata | This is the "R" of RAG. It decides which passages the model may read |
| `llm.py` | One function, `chat()`, that calls the local Ollama server at `127.0.0.1:11434`. Low temperature (0.1), JSON-schema-constrained output, `num_ctx = 4096`. `warm_up()` and `is_available()` | The only door to the model. Everything stays on the machine; nothing goes to the internet |
| `agent_prompts.py` | The prompts and JSON schemas for the three model calls: UNDERSTAND, COMPOSE, VERIFY | One small job per prompt works far better for a 3B model than one huge prompt |
| `agent.py` | `run_agent()`: the five-step controller (below). **This is the main brain** | Turns a messy chat message into a checked, cited answer |
| `guide.py` | Hand-written practical help (what to do in the first hour, who bears the loss for each fraud type, helplines). Written by us, not by the AI | Money-critical advice must not depend on a 3B model's mood. It also fixes known weak spots of the model |
| `answer.py` | The older single-pass pipeline (`NYAY_AGENT=0`) plus **shared safety helpers**: JSON parsing, the "section number must really exist in the cited source" check, citation formatting, disclaimer and helpline text | Fallback pipeline and the safety code the agent reuses |
| `prompts.py` | The single-pass prompts and `build_context()`, which lays the retrieved passages out as numbered `[1] ... [2] ...` sources | Numbered sources are how the model can say "this claim comes from [2]" |
| `cache.py` | Stored answers for the four suggestion chips on the Ask page. Used **only** for a first message with no history that exactly matches a chip | Instant answers for the demo. **Caveat:** `rag/cached_answers.json` does not exist on this machine right now, so the cache is effectively empty and every question goes through the agent. Run `python -m rag.cache` before the demo if you want the chips instant, and read the output first |
| `backend/app/routers/ask.py` | FastAPI endpoints `/api/ask`, `/api/ask/stream` (progress events), `/api/ask/status`. Requires a valid login token (401 otherwise) | Connects the browser to the agent. A plain `def` so the slow model call runs in a worker thread and does not freeze login |

Test and tooling files (not part of the live path): `retrieve_test.py` (retrieval accuracy: 86% hit@5 hybrid vs 72% vector-only), `agent_eval.py` (checks answers for required/forbidden points), `test_answer.py`, `try_it.py` (type a question, see the hits), `demo_check.py`.

### The five steps inside `run_agent()` (`agent.py`)

```
User question + earlier chat turns
        |
 1. UNDERSTAND   LLM call 1 (max 380 tokens). Reads the chat and returns JSON:
                 in_scope?  category  facts (money lost? shared OTP? days before reporting?)
                 up to 3 search queries in legal wording.
                 If out of scope -> polite refusal, stop.
        |
 2. SEARCH       No LLM. hybrid search for the original question + each rewritten query
                 (k=4 each), merged with RRF to the best 4 passages.
                 If nothing found -> "not in my documents" + helpline, stop.
        |
 3. COMPOSE      LLM call 2 (max 800 tokens). Gets the facts + the 4 numbered passages.
                 Must return answer points and steps, each tagged with a source number.
        |
 4. VERIFY       (a) code check: any "Section N" in a claim must literally appear in the
                     cited passage, else the claim is dropped.
                 (b) LLM call 3: fact-checks every claim against its source.
                     A claim not explicitly approved is deleted.
        |
 5. ASSEMBLE     Keep surviving claims, build citations from stored metadata (not typed by
                 the model), add the follow-up question if a key fact is missing,
                 add the hand-written guide, disclaimer and helpline.
```

So **3 model calls per question**, plus the fixed searches. This is why a CPU-only laptop needs 40 to 75 seconds: it generates only ~10 to 14 tokens per second.

---

## 4. Where everything is stored

| What | Where | Format | Created by | Re-created when |
|---|---|---|---|---|
| Original source files (PDFs, books, judgments) | `D:\project_sem_9\banking_corpus` and `...\text_extrected_data` (paths set in `config.py`, overridable with `NYAY_CORPUS_DIR` / `NYAY_TEXT_DIR`) | PDF / TXT / CSV / XLSX | You (collected) | Never by code |
| Hand-checked texts | `backend/rag/curated/` (e.g. `rbi_2017_liability_tables.txt`) | TXT | You | Never by code. Used where PDF extraction scrambles tables |
| Extracted plain text | `backend/rag/data/extracted/<id>.txt` (49 files, 6.8 MB) | TXT, pages separated by `\f` | `extract.py` | First ingest, or delete the file to force re-extraction |
| **Vector database (chunks + embeddings + metadata)** | `backend/rag/data/chroma_multilingual-e5-small/` (33 MB; `chroma.sqlite3` plus index folders) | ChromaDB (SQLite + HNSW index), cosine distance, collection `nyay_legal` | `ingest.py` | `python -m rag.ingest` (use `--reset` to wipe) |
| BM25 keyword index | **RAM only** | Python dict of word to (chunk, count) | `retrieve.py:_bm25()` | Every server start (from the chunk texts in ChromaDB) |
| Embedding model weights | `~/.cache/huggingface/hub/models--intfloat--multilingual-e5-small` | safetensors | First download | Never. `config.py` sets `HF_HUB_OFFLINE=1` once cached, so no network |
| LLM weights (`qwen2.5:3b`, 1.9 GB) | Ollama's own store (`~/.ollama`) | GGUF, quantised | `ollama pull qwen2.5:3b` | Never |
| Cached chip answers | `backend/rag/cached_answers.json` | JSON | `python -m rag.cache` | Rebuild after changing documents, prompts or model. **Currently not present** |
| Users (name, email, bcrypt password hash, phone) | MySQL database `nyaya_mitra`, table `users` (`backend/app/models.py`) | SQL | Signup | Per signup |
| **Login token (JWT)** | Browser `localStorage` under the key `token` | Signed string | Backend `create_access_token()` on login | Each login; expires after 7 days |
| **Chat history** | React state in the browser tab (`AskNyaya.jsx`), sent with each request | In-memory JS | The page | **Lost on refresh. Not stored on the server or in any database** |

Two points that surprise people:

1. **Different embedding models never share a database.** The folder name includes the model name (`chroma_multilingual-e5-small`, `chroma_all-MiniLM-L6-v2` also exists). Vectors from two models are not comparable, so switching the model means re-running ingest into a new folder. The older `chroma/` and `chroma_all-MiniLM-L6-v2/` folders are leftovers from experiments.
2. **The whole `backend/rag/data/` folder is git-ignored.** It is generated. Anyone who clones the repo must run `python -m rag.extract` and `python -m rag.ingest` (and have the source documents) to rebuild it.

### What a stored chunk looks like

One row in ChromaDB holds four things:

```
id        bns_2023:00021
document  "Bharatiya Nyaya Sanhita, 2023 | Section 318: Cheating\n318. Cheating.—(1) Whoever ..."
embedding [0.021, -0.113, 0.048, ... 384 numbers ...]
metadata  doc_id, doc_title, source_type, tier, categories, section, section_title, page
```

The text is stored **next to** its vector, so after the search finds the best vectors, the original wording is returned directly. Nothing has to be re-read from a PDF.

---

## 5. How it chooses which documents to use (Phase B, step 2 in detail)

For each search query (`retrieve.py:search()`):

1. **Embed the question** with the `query:` prefix: one 384-number vector. (The only embedding work at question time.)
2. **Vector search**: ChromaDB returns the ~24 nearest chunks by cosine similarity (pool = `k x 6`), limited to `tier in (1, 2)` by a metadata filter inside the database.
3. **Keyword search (BM25)**: the same question is split into words, stop words removed, crudely stemmed (cheating/cheated to cheat), and scored against every chunk with BM25 (rare words count more; long chunks are normalised). Also top ~24, tier-filtered.
4. **Category filter**: if the agent decided the case is `upi_fraud`, keep only chunks whose document is tagged `upi_fraud` or `general`.
5. **Fusion (RRF)**: each chunk gets `weight / (60 + rank)` from each list, summed. A chunk ranked high by **both** meaning and keywords rises to the top. The weight is the authority prior: a statute outranks a research paper that discusses the same thing.
6. The agent runs this for the original question plus up to 3 rewritten legal-wording queries (and one fixed "how to report" query when money was lost), then fuses those lists again with RRF and keeps the best **4** passages (`CONTEXT_K`), each cut to 1,000 characters so they fit the 4,096-token window.

**Why hybrid?** Vector search finds "money debited without my consent" near "unauthorised electronic transaction" even with no shared words, but can miss an exact term like "Section 66D". Keyword search is the opposite. Together they cover both. Measured on our test set: hit@5 of **86% hybrid vs 72% vector-only**.

**Is the choice deterministic?** Yes for retrieval: same question, same database, same passages. The LLM steps use temperature 0.1, so wording can vary slightly but facts stay tied to the passages.

---

## 6. Faculty Q&A

**1. Did you train a model?**
No. We run an existing open model (`qwen2.5:3b` through Ollama) and give it our own verified documents at question time. That is RAG: retrieve, augment, generate. Training would need GPUs, large data and months, and would still hallucinate.

**2. Does it read the PDFs every time a user asks?**
No. PDFs are processed once (ingest). A question searches the stored chunks and vectors in ChromaDB. Only the ~12 words of the question are embedded at question time.

**3. Where are the documents stored?**
The original files are in the corpus folders. The searchable form (text + 384-number vector + metadata for 1,787 chunks) is in `backend/rag/data/chroma_multilingual-e5-small/` (33 MB, ChromaDB on SQLite). Extracted plain text is in `data/extracted/`.

**4. What is a token? Where are tokens stored?**
There are three meanings; ask which one they mean.
- *LLM tokens*: pieces of words (~4 characters). They are **not stored**. They exist only during one model call. Limit: `num_ctx = 4096` tokens for prompt plus reply. Our speed: ~10 to 14 generated tokens per second.
- *BM25 tokens*: words after lowercasing, stop-word removal and stemming. Stored only in RAM, rebuilt at each server start.
- *Login token (JWT)*: stored in the browser's `localStorage`; the server stores nothing (it just verifies the signature with `JWT_SECRET_KEY`). Valid 7 days.

**5. What is an embedding and where is it stored?**
A list of 384 numbers that represents the meaning of a text. Similar meaning gives nearby numbers. Stored in ChromaDB next to each chunk. Made once at ingest by `multilingual-e5-small`.

**6. Why 1,200-character chunks?**
About 300 tokens: small enough to match precisely and to fit four in the 4,096-token window, large enough to keep a legal paragraph whole. The 150-character overlap protects sentences cut at the edge. Statutes are split at section boundaries.

**7. Why not send the whole law to the model?**
The model's window is 4,096 tokens (about 16,000 characters) and the corpus is far larger. Even if it fitted, a CPU reads only so many tokens per second, and a small model gets confused by irrelevant text. Retrieval picks the 4 relevant passages.

**8. How do you stop it from hallucinating?**
Seven layers: (1) it may use only the retrieved sources; (2) a strict prompt; (3) low temperature; (4) every claim must carry a source number; (5) code checks that any "Section N" in a claim really appears in the cited passage; (6) a second LLM pass fact-checks each claim and **deletes** any it does not explicitly approve; (7) honest fallbacks: out of scope, "not in my documents", or show the raw provisions. Citations are built from stored metadata, never typed by the model, so they cannot be invented.

**9. Is it 100% accurate?**
No, and we say so. It is a 3B model on a laptop. Retrieval accuracy was measured (hit@5 86%). Weak spots we found: summaries of liability rules and Aadhaar-loan cases were weak, which is why `guide.py` provides hand-written fraud-type guidance. It is information, not legal advice; the disclaimer and the 1930 helpline are always shown.

**10. Why a local model and not ChatGPT/Claude API?**
Privacy (users describe frauds with bank details; nothing leaves the machine), no per-question cost, works offline, and full control for a student project. Trade-off: slower (40 to 75 s on CPU) and a weaker model. A GPU or a 7B model would improve both.

**11. Why ChromaDB, and why not a framework like LangChain?**
ChromaDB is a local embedded vector database: no server, one folder, supports metadata filters. For 1,787 chunks anything bigger is unnecessary. We hand-wrote the pipeline (about 2,800 lines) so we can explain every line and it has few dependencies. Frameworks hide the steps we are asked to understand.

**12. What are tiers, and are all tiers used?**
Tier 1 = core law and RBI rules, tier 2 = supporting (cases, papers), tier 3 = bulk background. `search()` has an optional `fallback_below` parameter that would also search tier 3 when the best match is weak, but **the live agent does not pass it**, so tier 3 (291 chunks) is stored but not searched in the running system. Be ready to say this honestly, and that turning it on is a one-argument change.

**13. How do you decide a question is in scope?**
Step 1 of the agent asks the model for `in_scope` (banking, UPI or loan fraud in India and related law). If false, it returns a polite refusal and the helpline without searching.

**14. Does it remember the conversation?**
Within one chat tab, yes: the browser sends the earlier turns with each request, and step 1 uses them (so "what about the bank?" works). It is not stored on the server, and it is gone when the page is refreshed.

**15. What happens when you add a new document?**
Add one entry to `manifest.py`, then `python -m rag.ingest --only <id>`. Only that document is extracted, chunked, embedded and upserted. Restart the server so the in-RAM keyword index rebuilds. Rebuild the chip cache if you use it.

**16. What if the AI model is not running?**
`llm.LLMUnavailable` is caught. The system returns the most relevant provisions from search with a message that the AI service is down. Retrieval works without the LLM.

**17. How are Hindi/Hinglish questions handled?**
The embedding model is multilingual, so meaning-search works across languages. The keyword (BM25) side is English-only, and the corpus is English. The UNDERSTAND step rewrites the question into English legal queries. Native Hindi quality is an honest limitation of a 3B model.

**18. Why is it slow, and how did you speed it up?**
No GPU: ~10 to 14 tokens/s, three model calls per question, and each call must first read its prompt. Measures: model kept loaded (`keep_alive` 30 min plus warm-up at startup), only 4 short sources, short capped outputs, JSON-constrained output (no wasted tokens), streamed progress to the UI so the user sees "Reading your situation / Searching / Writing / Fact-checking", and optional cached chip answers.

**19. How do you know retrieval works?**
`retrieve_test.py` runs a labelled question set and counts how often an expected document is in the top 5: 86% hybrid vs 72% vector-only. `agent_eval.py` checks full answers for required and forbidden content. Both are in the repo.

**20. Who can use it? Is the API protected?**
Only registered users. `/api/ask` requires a Bearer token; a missing or expired token returns 401. Passwords are bcrypt-hashed. The server refuses to start if `JWT_SECRET_KEY` is missing or weak.

**21. What are the limitations and next steps?**
Limits: 3B model, CPU speed, English corpus, some documents still missing (RBI Digital Lending Directions, Ombudsman Scheme 2021, NPCI dispute rules, one scanned paper needs OCR), tier 3 unused, chip cache not generated. Next: a GPU or 7B model, add the missing documents, OCR, tier-3 fallback, server-side chat history, a user feedback button, and a larger evaluation set.

---

## 7. Commands to remember (run from `backend/`)

```
python -m rag.extract                 # PDFs -> text (cached in data/extracted)
python -m rag.ingest                  # build the vector DB (tiers 1, 2)
python -m rag.ingest --only <doc_id>  # add or refresh one document
python -m rag.ingest --reset          # wipe and rebuild
python -m rag.try_it "your question"  # see which passages are retrieved
python -m rag.retrieve_test           # retrieval accuracy
python -m rag.agent_eval              # full-answer checks
python -m rag.cache                   # build chip-answer cache (read it afterwards)
ollama pull qwen2.5:3b                # one-time model download
python run.py                         # start the API (warms up RAG + model)
```

## 8. One-minute summary to say out loud

"We did not train a model. In advance, we converted 36 verified legal documents into 1,787 searchable chunks, each stored as text plus a 384-number meaning vector in a local ChromaDB. When a user asks something, a small local model first extracts the facts and rewrites the question in legal terms, our code runs a hybrid meaning-plus-keyword search over the stored chunks, the model writes an answer using only the four best passages with a source number on every claim, and then our code and a second model pass delete anything the sources do not support. Documents are read once; only the question is processed each time. Everything runs on one laptop, so no user data leaves the machine."
