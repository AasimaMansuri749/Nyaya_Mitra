# NyayaMitra RAG Architecture: Diagram & Detailed Explanation

![NyayaMitra RAG Architecture](./NyayaMitra_RAG_Flow_Simple.png)

---

## 30-Second Presentation Summary

> *"Our RAG system works in two phases. First, **offline**, we take verified legal documents like RBI circulars, BNS, and the IT Act, clean the PDF noise, split them into 1,200-character section-aware chunks, convert each into a 384-number embedding using `multilingual-e5-small`, and store them in ChromaDB. Second, **online** for every user question, the agent first understands the facts and rewrites the query into legal terms, then runs a **hybrid search** combining ChromaDB meaning search and BM25 keyword search, merges them with **RRF** to pick the **top 5** passages, lets **Qwen 2.5 3B** compose a cited answer, and finally **verifies** and drops any unsupported claims before showing the answer, steps, and citations."*

---

## 1. Offline: Build the Knowledge Base (Run Once)

> **Key point:** PDFs are **never** opened when a user asks a question. Heavy document processing runs once in advance via `python -m rag.ingest` (from `backend/`).

### 1.1 `Legal documents (RBI, BNS, IT Act)` — `backend/rag/manifest.py`
* **What it does:** Acts as the master registry controlling which source documents enter the knowledge base.
* **How it works:** Each entry specifies an `id`, file path, `source_type` (`statute`, `regulation`, `procedure`, `case_law`, etc.), `categories` (`banking_fraud`, `upi_fraud`, `loan_fraud`, `general`), and a **tier**:
  * **Tier 1 (Core)** & **Tier 2 (Supporting):** Searched by default.
  * **Tier 3 (Bulk / Fallback):** Stored in ChromaDB, not searched by default (keeps synthetic demo data and textbooks from polluting answers).
  * **Tier 0 (Excluded):** Blocked with an audit note (duplicates, mislabelled PDFs, scanned PDF needing OCR).

### 1.2 `Extract, clean (Remove noise)` — `backend/rag/extract.py` + `backend/rag/clean.py`
* **What it does:** Converts raw files (`.pdf`, `.txt`, `.csv`, `.json`, `.xlsx`) into clean, paragraph-structured text.
* **How it works:**
  * `extract.py` reads PDFs via PyMuPDF (`fitz`) or `pdftotext`, inserting form-feed (`\f`) page breaks so citations can report exact page numbers, and caches outputs in `backend/rag/data/extracted/<id>.txt`.
  * `clean.py` removes bare page numbers, print timestamps, URLs, repeated running headers/footers, and statute amendment footnotes, and rejoins hard-wrapped PDF lines into complete paragraphs.

### 1.3 `Chunk (1200 chars, by section)` — `backend/rag/chunk.py`
* **What it does:** Splits cleaned text into focused, searchable pieces (~300 tokens each).
* **How it works:**
  * Target size `CHUNK_CHARS = 1200`, with `CHUNK_OVERLAP = 150` characters carried over at a word boundary so sentences split at the edge remain intact.
  * **Section-aware:** Detects statute section headings (e.g., `318. Cheating.—`) and never crosses a section boundary (`Section 318` never mixes with `Section 319`).
  * Prepends a metadata header line (e.g., `Bharatiya Nyaya Sanhita, 2023 | Section 318: Cheating`) so the embedding itself encodes the source identity.

### 1.4 `Embed (e5-small, 384-d)` — `backend/rag/embedder.py`
* **What it does:** Converts each chunk into a normalized **384-dimensional vector** representing its semantic meaning.
* **How it works:** Uses `intfloat/multilingual-e5-small` (runs on CPU and supports English, Hindi, and Hinglish). Prepends `"passage: "` to document chunks and `"query: "` to user queries (required by E5 for asymmetric search), with `normalize_embeddings=True` so cosine similarity equals the dot product.

### 1.5 `ChromaDB (Vectors, text, metadata)` — `backend/rag/ingest.py`
* **What it does:** Persists chunks, embeddings, and metadata in a local embedded **ChromaDB** database (`backend/rag/data/chroma_multilingual-e5-small/`, collection `nyay_legal`, configured with `hnsw:space: cosine`).
* **Why it matters:** Upserting in batches of 64 by stable chunk IDs (`bns_2023:00021`) allows safe updates (`python -m rag.ingest --only <doc_id>`) without retraining any model.

---

## 2. Online: Answer Each Question

> **Key point:** Every live question is handled by a structured 5-step agent (`backend/rag/agent.py`) via `POST /api/ask/stream` (`backend/app/routers/ask.py`). Questions about the website itself are answered instantly by `app_info.py` without calling the LLM.

### 2.1 `User question (English or Hinglish)` — `src/pages/AskNyaya.jsx` → `ask.py`
* **What it does:** Sends the user's message and up to 12 turns of conversation history (with a JWT Bearer token) to FastAPI.
* **Fact tracking:** `backend/rag/case_state.py` deterministically extracts explicit facts stated by the user across turns (e.g., whether an OTP was shared, how quickly they reported to the bank, amount lost).

### 2.2 `Understand (LLM writes queries)` — `agent.py` (Step 1) + `agent_prompts.py`
* **What it does:** LLM Call 1 (`UNDERSTAND_SYSTEM`, constrained by `UNDERSTAND_SCHEMA`) checks `in_scope`, extracts structured case facts, and writes **2–4 formal legal search queries**.
* **Why it matters:** Citizens use everyday wording (*"money debited without my OTP"*), whereas RBI circulars use formal terms (*"unauthorised electronic banking transaction"*). Query rewriting bridges this **vocabulary gap**.

### 2.3 `Hybrid search (Vector (meaning) + BM25 (keywords))` — `backend/rag/retrieve.py`
* **What it does:** Searches both the user's original question and the LLM-rewritten queries across Tiers `1` and `2` (filtered by category when applicable) using two complementary rankers:
  * **Vector search (ChromaDB):** Finds chunks with similar *meaning*, including Hindi/Hinglish queries.
  * **BM25 keyword search (in-RAM `_BM25`):** Built from ChromaDB chunk texts on startup; finds *exact* statutory words and section numbers (`cheating`, `66D`, `Aadhaar`) using TF-IDF and document length normalization.
* **Measured impact (`backend/rag/retrieve_test.py`, 29 covered questions):** Raised **`Hit@5` from `72%` (vector-only) to `86%` (hybrid)** and **`Hit@3` from `66%` to `72%`**.

### 2.4 `Rank and fuse (RRF, top 5)` — `retrieve.py` + `agent.py` (`_fuse`)
* **What it does:** Merges the ranked lists from Vector + BM25 (and across multiple queries) using **Reciprocal Rank Fusion** (`RRF_K = 60`):
  $$\text{Score}(d) = \sum \frac{\text{SOURCE\_WEIGHT}(d)}{60 + \text{rank}(d)}$$
* **Authority weighting:** `SOURCE_WEIGHT` prioritizes binding rules (`statute`, `regulation`, `procedure`, `govt_release` = `1.0`) above `case_law` (`0.85`) and `research`/`textbook` (`0.7`). The top **5** passages (`AGENT_CONTEXT_K = 5`) are passed to the next step.

### 2.5 `Compose (Qwen 2.5 3B)` — `agent.py` (Step 3) + `backend/rag/llm.py`
* **What it does:** LLM Call 2 (`COMPOSE_SYSTEM`, `temperature=0.1`, `num_ctx=4096`) runs locally through **Ollama** (`127.0.0.1:11434`) using `qwen2.5:3b` and `COMPOSE_SCHEMA` (JSON-constrained output).
* **Grounding rule:** Every `answer_point` (`rule`, `applies`, `next`) and `step` must cite the exact `[source]` index it came from.

### 2.6 `Verify (Drop unsupported)` — `agent.py` (Step 4)
* **What it does:** A two-layer verification gate before anything reaches the user:
  1. **Deterministic code checks:** `_remove_unsupported_sections()` drops any sentence citing a `Section N` that does not literally appear in that cited source; additional checks drop outcome promises and statements contradicting confirmed user facts.
  2. **LLM fact-check (Call 3, `VERIFY_SYSTEM`):** Evaluates each claim against its source text with a **default-deny rule**—any claim not explicitly marked `supported: true` is deleted.

### 2.7 `Answer (Steps and citations)` — `agent.py` (Step 5) + `guide.py` + `ChatBubble.jsx`
* **What it does:**
  * Builds **citations strictly from stored metadata** (`format_citation()`, never generated by the LLM).
  * Attaches a **follow-up question** if a key fact (e.g., when the bank was notified) is still missing.
  * Merges deterministic, non-LLM practical guidance from `backend/rag/guide.py` (immediate steps, helpline `1930` / `cybercrime.gov.in` / RBI Ombudsman, document checklist, and copy-ready complaint letters).
  * Streams stage progress and final `AskResponse` JSON to `src/components/ChatBubble.jsx` via Server-Sent Events (with graceful `retrieval_only` fallback if Ollama is offline).

---

## 3. Ready-to-Paste Content Missing from `NyayaMitra_Final_Presentation.pptx`

Use the blocks below to add the missing RAG content to your PPT without duplicating what is already on Slides 1–27.

---

### Update for Slide 11 · `Tools and Technologies`
Add these missing items under **Development Tools / Backend Technologies**:
* **Local LLM Runtime:** Ollama (`127.0.0.1:11434`) serving `qwen2.5:3b`
* **Retrieval & Embeddings:** `SentenceTransformers` (`multilingual-e5-small`), `ChromaDB`, In-RAM `BM25`
* **PDF Extraction:** `PyMuPDF` (`fitz`) / `pdftotext`

---

### Update for Slide 28 · `RAG`
* **Replace image** with `./NyayaMitra_RAG_Flow_Simple.png`.
* **Speaker note:** Explain the two phases—**Offline** (run once to build ChromaDB) vs. **Online** (`Understand` → `Hybrid Search` → `RRF Top 5` → `Compose` → `Verify` → `Answer`).

---

### New Slide 28B · `Knowledge Base & Data Governance`
**Title:** Curated Legal Knowledge Base (`manifest.py`)

**Slide Bullets:**
* **36 verified Indian legal documents → 1,787 chunks** (384-d vectors in ChromaDB)
* **Section-aware chunking:** 1,200 chars (~300 tokens), 150-char overlap, never crosses legal sections
* **Tiered Authority System:**
  * **Tier 1 (Core, 695 chunks):** RBI 2017 & 2026 circulars, BNS 2023, IT Act 2000, NCRP SOP, key case law
  * **Tier 2 (Supporting, 801 chunks):** Annual reports, PSS Act 2007, KYC Direction, IndicLegalQA (6 bank-fraud cases)
  * **Tier 3 (Bulk/Fallback, 291 chunks):** Textbooks, superseded 2024 rules, synthetic demo cases *(excluded from default search)*
  * **Tier 0 (Excluded):** Duplicates, mislabelled PDFs, scanned PDF needing OCR

---

### New Slide 28C · `Why Hybrid Retrieval? (Vector + BM25 + RRF)`
**Title:** Solving Retrieval Gaps with Hybrid Search

**Slide Bullets:**
* **Problem with Vector-Only Search:**
  * Missed exact statutory terms (e.g., `"cheating"` → BNS Section 318)
  * Vocabulary gap between citizen wording (*"without OTP"*) and RBI wording (*"unauthorised electronic banking transaction"*)
* **Our Hybrid Solution:**
  * **Dense Vector (`multilingual-e5-small`):** Captures meaning, paraphrases, and Hindi/Hinglish
  * **Sparse Lexical (`BM25`):** Captures exact legal terms, section numbers, and rare words
  * **RRF (`k = 60`) + `SOURCE_WEIGHT`:** Merges rankings without scale mismatch and ranks binding rules (`1.0`) above case law (`0.85`) and commentary (`0.7`)

**Benchmark Table (29 covered questions out of 34 in `retrieve_test.py`):**

| Retrieval Method | Hit@3 | Hit@5 | Banking | UPI | Loan |
|---|---:|---:|---|---|---|
| Vector-only | 66% | 72% | 15/21 | 3/3 | 3/5 |
| **Hybrid + Authority Weights** | **72%** | **86%** | **18/21** | **3/3** | **4/5** |

---

### New Slide 28D · `5-Step Agent, Anti-Hallucination & Fallbacks`
**Title:** Safety Net: How We Prevent Legal Hallucinations

**Slide Bullets:**
* **Why a 5-Step Agent (`agent.py`)?** Splitting into focused JSON-schema steps lets `qwen2.5:3b` perform reliably on an 8 GB CPU laptop:
  1. **`UNDERSTAND`:** Extracts facts across chat turns (`case_state.py`) + rewrites 2–4 legal queries
  2. **`SEARCH`:** Hybrid search over original + rewritten queries → Top 5 passages
  3. **`COMPOSE`:** Generates cited JSON claims (`temperature = 0.1`, `num_ctx = 4096`)
  4. **`VERIFY`:** Regex check drops unverified `Section N` citations + default-deny LLM fact-check deletes unsupported claims
  5. **`ASSEMBLE + guide.py`:** Attaches metadata-built citations (never LLM-written) + deterministic steps, `1930` helpline, and complaint templates
* **Graceful Fallback:** If Ollama is offline, `retrieval_only` mode returns matching legal provisions + `guide.py` steps instead of failing.

---

### Update for Slide 29 · `Local Model + RAG Output`
* **Replace screenshot** (currently Home Page) with a screenshot of the **Ask Nyaya Mitra** chat showing:
  * Situation & Rights explanation
  * Immediate steps + `1930` / `cybercrime.gov.in` contacts
  * Copyable complaint template
  * *"Legal provisions this is based on"* citations

---

### Update for Slide 39 · `Future Work` *(Move before `Thank you`)*
Keep existing items (updating *"Voice-Based Assistance"* to *"Multilingual Voice Assistance"*), and add:
* **Corpus Expansion & OCR:** Add RBI Digital Lending Directions, RBI Ombudsman Scheme 2021, NPCI UPI dispute SOP, and OCR for scanned PDFs.
* **Model & Reranking Upgrade:** Test a 7B+ model or GPU inference and add a cross-encoder reranker.
