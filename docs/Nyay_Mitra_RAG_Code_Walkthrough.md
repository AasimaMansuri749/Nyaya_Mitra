
# Nyay Mitra: Local LLM + RAG, Code Walkthrough and Presentation Guide

A line-by-line study guide to the `backend/rag/` code, written so that you can understand it, explain it to others, and turn it into a PPT.

> Everything here was checked against the real code in `backend/rag/` and `backend/app/routers/ask.py`. Numbers (1,787 chunks, 36 documents, 86% hit@5, 7/11) come from the project's own database and logs, not from guesses.

## How to use this document

| If you want to... | Read |
|---|---|
| Get the whole idea in 5 minutes | Part 1 and Part 2 |
| Understand every file and line | Parts 4 and 5 (in pipeline order) |
| See one question travel through the system | Part 6 |
| Know what to say when someone asks "why?" | Part 3 (options and choices) and Part 8 (questions) |
| Build the PPT | Part 9 (slide-by-slide plan with speaker notes) and Part 10 (demo script) |
| Revise the night before | Part 11 (cheat sheet) |

Each file section in Parts 4 and 5 has the same layout: **Purpose**, **Where it sits in the flow**, a **line-by-line table** (what the line does, why it is written that way, the alternatives), then **Must-know** and **Say this in the presentation**.

---

# Part 1. The big picture

## 1.1 The problem in one paragraph

A person loses money to a UPI, card or loan-app scam. They need to know two things quickly: **what are my rights** (who bears the loss, which law applies) and **what do I do right now** (who to call, what to file). A wrong answer costs real money, so the answer must be correct, must show where it came from, and must not be invented.

## 1.2 The solution in one sentence

> **The LLM is the writer, the documents are the facts, and our code is the safety net.**

We do not train a model. We run a small open model **on our own laptop** (Ollama, `qwen2.5:3b`), and for every question we first **search our own verified legal documents**, hand the best passages to the model, and make it write only from them. Then our code **checks** what it wrote.

That pattern is called **RAG: Retrieval-Augmented Generation**.

## 1.3 The two phases

```
PHASE A: BUILD THE KNOWLEDGE BASE  (offline, run once, python -m rag.ingest)

 manifest.py -> extract.py -> clean.py -> chunk.py -> embedder.py -> ingest.py -> ChromaDB
 which files    PDF to text   remove junk  cut into     text to        save         1,787 chunks
                                           pieces       384 numbers                 36 documents

PHASE B: ANSWER A QUESTION  (online, every request)

 Browser -> ask.py (FastAPI) -> agent.py
              1 UNDERSTAND  (LLM call 1) facts + search queries
              2 SEARCH      retrieve.py: meaning search + keyword search, merged
              3 COMPOSE     (LLM call 2) answer written from numbered sources
              4 VERIFY      regex check + (LLM call 3) fact-check each claim
              5 FOLLOW-UP   ask for a missing fact if it changes the advice
           -> guide.py adds steps, contacts, documents, complaint letters (no AI)
           -> answer + citations + trace back to the browser
```

## 1.4 The numbers you can quote

| Fact | Value | Where it comes from |
|---|---|---|
| Documents in the database | 36 | live ChromaDB |
| Chunks (searchable pieces) | 1,787 (tier 1: 695, tier 2: 801, tier 3: 291) | live ChromaDB |
| Searched by default | tiers 1 and 2, so 1,496 chunks | `search(... tiers=(1, 2))` |
| Embedding size | 384 numbers per chunk | `multilingual-e5-small` |
| Chunk size | about 1,200 characters, roughly 300 tokens, 150 overlap | `config.py` |
| Retrieval quality | hit@5 = 86% (hybrid) vs 72% (meaning only), on 29 covered test questions | `rag/PROGRESS.md` |
| Model | `qwen2.5:3b`, 3 billion parameters, about 1.9 GB on disk | `ollama list` |
| Speed on a CPU-only 8 GB laptop | about 10 to 14 tokens/s; 40 to 75 s per question | `config.py` comment and `PROGRESS.md` |
| Old single-pass pipeline on our fact test | 7 of 11 scenarios passed, 56 s per question on average | `rag/data/eval_baseline_qwen25_3b.log` |

Be honest about the last two rows in the presentation. Section 7.3 gives the wording.

---

# Part 2. Concepts you must know

Read this part first. The code makes sense once these twelve ideas are clear. Each has a plain definition, a picture you can use on a slide, and where it appears in our code.

## 2.1 LLM (large language model)
A program trained on a huge amount of text to **predict the next word**. Repeating that prediction gives sentences, answers, code. It does not "look things up"; it generates what is statistically likely. That is why it can sound confident and be wrong (**hallucination**).
*In our code:* `qwen2.5:3b`, called from `llm.py`.

## 2.2 Parameters, "3B", and quantisation
"3B" means 3 billion learned numbers (weights). More parameters usually means better reasoning but more RAM and slower speed. Quantisation stores each weight in fewer bits (for example 4 bits instead of 16), which shrinks a 3B model to about 1.9 GB so that it fits an 8 GB laptop with little quality loss.
*In our code:* Ollama downloads the quantised version when you run `ollama pull qwen2.5:3b`.

## 2.3 Token and context window
A **token** is a piece of a word (about 4 characters of English). The **context window** is the maximum number of tokens the model can read **plus** write in one call. Everything you send (rules, sources, question) and everything it writes must fit.
*In our code:* `num_ctx: 4096` in `llm.py`. Four sources of up to 1,000 characters each is about 1,000 tokens, plus rules and question, so we stay inside 4,096.

## 2.4 Prompt, system message, user message
The **system message** sets the model's role and rules. The **user message** carries the task. We put "use ONLY the sources" in the system message and the sources and question in the user message.
*In our code:* `prompts.py` and `agent_prompts.py`.

## 2.5 Temperature
Controls randomness. 0 is nearly deterministic (always the likeliest word); 1 is creative. Legal answers must be factual and repeatable, so we use 0.1, and 0.0 for the query rewrite.
*In our code:* `chat(..., temperature=0.1)` in `llm.py`.

## 2.6 Structured output (JSON schema)
Small models often break JSON formatting. Ollama can be given a **JSON schema** in the `format` field and then forces every token it generates to obey the schema (constrained decoding). We get fields like `answerable`, `answer_points`, `source` reliably, so the code can check them.
*In our code:* `ANSWER_SCHEMA`, `UNDERSTAND_SCHEMA`, `COMPOSE_SCHEMA`, `VERIFY_SCHEMA`; passed as `schema=`.

## 2.7 Embedding
A list of numbers (here **384**) that captures the **meaning** of a text. Texts with similar meaning get nearby lists. "Money debited without my consent" lands near "unauthorised electronic banking transaction" although they share no words.
*In our code:* `embedder.py`, model `intfloat/multilingual-e5-small` (also understands Hindi and Hinglish).

## 2.8 Cosine similarity
How closely two embeddings point in the same direction. 1.0 = same meaning, 0 = unrelated. We normalise every vector to length 1, so cosine similarity is just the **dot product**. ChromaDB reports **distance** = 1 minus similarity, so our code converts back with `1 - dist`.
*In our code:* `normalize_embeddings=True`, `"hnsw:space": "cosine"`, `score = 1 - dist`, `np.dot(vec, emb)`.

## 2.9 Vector database and HNSW
A database that stores vectors and quickly returns the **nearest** ones to a query vector. Comparing a query with every vector works for 1,787 chunks but not for millions, so databases build an index (HNSW: a layered graph of "neighbour" links) for approximate nearest-neighbour search.
*In our code:* ChromaDB in a local folder (`PersistentClient`). No server to run.

## 2.10 BM25 (keyword search)
The classic ranking used by search engines. It scores a chunk higher when it contains the query's words, **rare words count more** (IDF), and **very long chunks are slightly discounted**. It finds exact things the meaning search can miss: "Section 66D", "Aadhaar", "cheating".
*In our code:* class `_BM25` in `retrieve.py`, hand-written (about 30 lines, no library).

## 2.11 Hybrid search and Reciprocal Rank Fusion (RRF)
Run both searches and merge the two ranked lists. RRF gives each chunk `1 / (60 + rank)` from each list and adds them. A chunk that is high in **both** lists wins. It only uses ranks, so the two scoring scales (cosine vs BM25) never need to be compared.
*In our code:* `search()` in `retrieve.py`; `_fuse()` in `agent.py`.

## 2.12 RAG, grounding and citation
**RAG** = Retrieve relevant text, **A**ugment the prompt with it, **G**enerate the answer from it. **Grounding** = every claim is tied to a source passage. **Citation** = the label of that source shown to the user. Ours are built from stored metadata (document title, section, page), **never typed by the model**, so they cannot be invented.
*In our code:* `citation()` in `retrieve.py`, `format_citation()` in `answer.py`.

## 2.13 Agent
A program where the model does **several small jobs in a row** and can use **tools** (here: the search function) instead of answering in one shot. Ours: understand, search, compose, verify, follow up. Small models do much better on short, single-purpose jobs than on one huge instruction.
*In our code:* `agent.py` and `agent_prompts.py`.

---

# Part 3. Options and choices: what we chose and why

Use this part when someone asks "why did you do it this way, and what else could you have used?"

## 3.1 Where does the knowledge come from?

| Option | How it works | Problem for us | Verdict |
|---|---|---|---|
| Train our own language model | Teach a new model from scratch | Needs billions of words and GPUs. Our legal text is tiny, so the model would be fluent but unreliable | No |
| Fine-tune a small model on our documents | Adjust an existing model's weights | Facts blur, hard to update when a law changes, hard to show a source | No |
| Plain LLM, no documents | Answers from memory | Invents section numbers and amounts; does not know 2026 RBI rules | No |
| **RAG** | Search documents, give passages to the model | Needs good search and checks | **Yes** |

## 3.2 Where does the model run?

| Option | Privacy | Cost | Needs internet | Our verdict |
|---|---|---|---|---|
| Cloud API (hosted model) | Victim's details leave the laptop | Pay per call | Yes | Not chosen: sensitive data |
| **Local via Ollama** | Stays on the machine | Free | Only to download | **Chosen** |
| Local via llama.cpp or LM Studio directly | Same | Free | No | Possible; Ollama is easier (one command, HTTP API, keeps the model loaded) |

## 3.3 Which local model?

| Model | Size | What we found |
|---|---|---|
| **`qwen2.5:3b`** (default in `config.py`) | about 1.9 GB | Fits 8 GB RAM. Retrieval and safety good; written summary sometimes muddles liability rules |
| `qwen3:4b`, `qwen3:4b-instruct` (installed) | about 2.5 GB | Tried for the agent; `llm.py` switches off "thinking" for `qwen3` and `deepseek-r1` |
| A 7B model | about 5 GB | Better quality, roughly 2x slower, tight on 8 GB |

Switch with an environment variable, no code change: `NYAY_LLM_MODEL=qwen3:4b`.

## 3.4 Which embedding model?

| Model | Languages | Dim | Note |
|---|---|---|---|
| **`intfloat/multilingual-e5-small`** | Many, incl. Hindi | 384 | Chosen: users write Hinglish. Needs `query:` and `passage:` prefixes |
| `all-MiniLM-L6-v2` | English | 384 | Fallback that is already supported (`NYAY_EMBED_MODEL=...`), has its own folder |
| Larger e5 or bge models | Many | 768 to 1024 | More accurate, slower on CPU, bigger database |

## 3.5 Which vector database?

| Option | Notes |
|---|---|
| **ChromaDB** (chosen) | Embedded, a folder on disk, no server, metadata filters, easy to demo |
| FAISS | Fast library, but you manage metadata and storage yourself |
| Qdrant, Weaviate, Pinecone | Servers or cloud; overkill for 1,787 chunks |
| pgvector | Good if you already run PostgreSQL |

## 3.6 How to cut documents (chunking)

| Option | Problem |
|---|---|
| Fixed size, ignore structure | Section 318 and 319 text mix; a sentence is cut in half |
| One chunk per whole document | Too big for the context window; the search is vague |
| **Section-aware, about 1,200 characters, 150 overlap, header line** (chosen) | A chunk never crosses a legal section; the overlap protects sentences at the edge; the header tells the embedding where the text comes from |

## 3.7 How to search

| Option | Strength | Weakness |
|---|---|---|
| Meaning only (vector) | Finds paraphrases | Can miss the literal word "cheating" for BNS 318 |
| Keywords only (BM25) | Exact legal terms | Misses "money taken without OTP" vs "unauthorised transaction" |
| **Hybrid + RRF + authority weights** (chosen) | Both | Slightly more code. Result: hit@5 went from 72% to 86% |

## 3.8 Framework or hand-written?

| Option | Notes |
|---|---|
| LangChain or LlamaIndex | Faster to start; many layers hide what happens, harder to explain line by line |
| **Plain Python + `chromadb` + `sentence-transformers` + `urllib`** (chosen) | Every step is visible and explainable. The whole pipeline (config to API router, without the guide text and tests) is about 1,700 lines |

---

# Part 4. Phase A: building the knowledge base (line by line)

Run once with `python -m rag.ingest` from the `backend/` folder. Read the files in this order. Line numbers refer to the current files.

## 4.1 `config.py`: every setting in one place

**Purpose:** change a path, size or model here and nowhere else. **Why:** if settings were scattered, tuning would mean hunting through files, and the presentation question "what can you tune?" would have no clean answer.

| Lines | Code (shortened) | What it does | Why / options |
|---|---|---|---|
| 5 to 8 | `RAG_DIR = Path(__file__).resolve().parent` and the folders below it | Finds the folder this file is in, then derives `data/`, `data/extracted/`, `curated/` | Using the file's own location makes the code work wherever the project is cloned. `pathlib.Path` is cleaner than string paths and works on Windows and Linux |
| 11, 12 | `CORPUS_DIR`, `TEXT_DIR` from `os.getenv(..., default)` | Where the raw PDFs and text files live. Environment variable overrides the default `D:\...` path | The same code runs on a teammate's laptop: `set NYAY_CORPUS_DIR=...` |
| 16 | `EMBED_MODEL = ... "intfloat/multilingual-e5-small"` | Which model turns text into vectors | Multilingual because users write Hindi and Hinglish. Option: `all-MiniLM-L6-v2` (English only) |
| 19 | `CHROMA_DIR = DATA_DIR / ("chroma_" + EMBED_MODEL.split("/")[-1])` | A separate database folder per embedding model | **Important:** vectors from different models cannot be compared. If one folder were shared, switching the model would silently give nonsense results |
| 21 | `COLLECTION = "nyay_legal"` | Name of the ChromaDB collection (like a table) | |
| 25 to 28 | `os.environ.setdefault(...)` four times | Silences warnings and progress bars from the libraries | `setdefault` only sets a value if the user has not already set it |
| 29 to 31 | `_model_cache = ...; if list(...glob("snapshots/*/model.safetensors")): os.environ.setdefault("HF_HUB_OFFLINE", "1")` | If the embedding model is already downloaded, tell Hugging Face not to use the network | Large downloads were unreliable on this network, and every start would otherwise try to contact the internet |
| 34 | `CHUNK_CHARS = 1200` | Target size of one chunk (about 300 tokens) | Too small = a chunk loses context; too large = vague match and less room in the prompt. 1,000 to 1,500 is a common range |
| 35 | `CHUNK_OVERLAP = 150` | How much of the previous chunk is repeated at the start of the next | So a sentence cut at the edge is whole in at least one chunk |
| 36 | `MIN_CHUNK_CHARS = 150` | Drop tiny fragments | Page numbers and stray headings would pollute search results |
| 39 | `TOP_K = 5` | Default number of results from `search()` | |
| 42 | `OLLAMA_URL = ... "http://127.0.0.1:11434"` | Where the local model server listens | `127.0.0.1` = this machine only, so nothing is exposed to the network |
| 43 | `LLM_MODEL = ... "qwen2.5:3b"` | Which model to ask | Change by env var `NYAY_LLM_MODEL` |
| 44 | `LLM_TIMEOUT = 240` | Seconds to wait for a reply | CPU-only laptops are slow; a short timeout would cut off valid answers |
| 45 | `LLM_KEEP_ALIVE = "30m"` | Keep the model in RAM for 30 minutes after the last use | Loading takes about 45 s; without this every question after a pause would pay that |
| 48 | `LLM_THREADS = ... 0` | CPU threads; 0 lets Ollama decide | The comment records a real measurement: 4, 8 and default threads all gave 12 to 14 tokens/s, and changing the value forces a model reload, so it is opt-in |
| 51 | `CONTEXT_K = 4` | How many sources the model gets | More sources = slower (the CPU must read every token) and a bigger chance of confusing a small model |
| 52 | `CONTEXT_CHARS = 1000` | Max characters taken from each source | Keeps the prompt inside the 4,096-token window |
| 53 to 56 | `REWRITE_QUERY`, `AGENT_VERIFY`, `USE_CACHE`, `USE_AGENT` | Feature switches read from env vars: `== "1"` turns a string into a boolean | Lets you turn the verifier off for speed, or the agent off to use the older pipeline, without editing code |

**Must-know:** the embedding model decides the database folder; chunk size and top-k trade accuracy against speed; the switches at the bottom are the live "knobs" you can mention.

**Say this:** "All tunable settings live in one file, and the important ones can be changed with environment variables, so we can swap the model or turn the fact-checker off without touching code."

## 4.2 `manifest.py`: which documents the bot may use

**Purpose:** a single list that decides what goes into the knowledge base. **Why:** a legal bot is only as trustworthy as its sources. Controlling the list in one reviewable file means we can say exactly what it knows.

| Lines | What it does | Why / options |
|---|---|---|
| 1 to 22 (docstring) | Explains each field: `id`, `root`, `path`, `title`, `source_type`, `tier`, `categories`, `note`, `keep_sections`, `keep_cases` | The file documents itself |
| 24 | `BANK, UPI, LOAN, GEN = "banking_fraud", ...` | Constants for the four categories, so a typo is a Python error, not a silent mismatch |
| 27 to 29 | `def _d(...)` returns a `dict` | A tiny helper so each document is one short line with defaults for `note`, `keep_sections`, `keep_cases` |
| 33 to 42 | `BNS_KEEP = {"61", "111", ..., "318", "319", ...}` | The Bharatiya Nyaya Sanhita has hundreds of sections; we keep only the ones about conspiracy, extortion, breach of trust, cheating, forgery, intimidation. Less noise and a smaller index |
| 44 to 188 | `MANIFEST = [ _d(...), ... ]` | The documents, grouped by tier (see below) |
| 191 to 193 | `active(tiers=(1, 2))` returns entries whose tier is in `tiers` | Tier 0 is never returned, so excluded files cannot sneak in |

**Tiers: the authority ladder (important for the presentation)**

| Tier | Meaning | Examples | How it is used |
|---|---|---|---|
| 1 | Core, always searched | RBI 2017 liability circular, RBI 2026 fraud directions, NCRP SOP, Supreme Court and consumer-commission cases, IT Act extract, BNS sections | Default |
| 2 | Supporting | Annual reports, law-school material, research papers, PSS Act, KYC Direction, IndicLegalQA (6 relevant cases) | Default |
| 3 | Bulk or background | Full IT Act, BNSS, BSA, PMLA, textbooks, superseded 2024 directions, synthetic cases | Only as fallback (not searched unless asked) |
| 0 | Excluded, kept so we remember why | Mislabelled files, duplicates, a scanned PDF needing OCR | Never |

**Source types:** `statute`, `regulation`, `procedure`, `govt_release`, `case_law`, `case_study`, `research`, `textbook`, `synthetic`. `retrieve.py` uses them for authority weights.

**Must-know:**
- `synthetic` (invented demo cases) and the scam-scenario sheet are tier 3 on purpose: they must never be cited as real law.
- `keep_cases` keeps only 6 of 1,253 Supreme Court Q&A cases because the rest are about unrelated topics.
- Excluded entries have a `note` explaining why (for example "text identical to the Credit/Debit Card Directions, mislabelled"). That is an audit trail.

**Say this:** "We did not dump everything into the database. Every document has a tier and a category, bad files are excluded with a written reason, and invented demo data can never be cited as law."

## 4.3 `extract.py`: PDF (and other formats) to text

**Purpose:** the model and the search can only read text. **Run:** `python -m rag.extract`. Output: one `.txt` per document in `data/extracted/`, with pages separated by the form-feed character `\f`.

| Lines | Code | What it does | Why / options |
|---|---|---|---|
| 12 to 20 | imports (`argparse`, `csv`, `json`, `re`, `shutil`, `subprocess`, `sys`, `zipfile`, `ElementTree`) | Standard library only for most formats | No heavy dependency just to read a spreadsheet |
| 25 to 28 | `try: import fitz ... except ImportError: fitz = None` | Use PyMuPDF if installed, else fall back | Works on a machine without PyMuPDF. Alternatives: `pdfplumber`, `pypdf` |
| 31 to 33 | `source_path(entry)` maps `"corpus" / "text" / "curated"` to the right root folder | Resolves where a manifest entry lives | Keeps the manifest free of long absolute paths |
| 36 to 46 | `pdf_to_text(path)` | With PyMuPDF: `"\f".join(page.get_text("text") for page in doc)`. Otherwise run the `pdftotext` command and read its output | The `\f` between pages lets `chunk.py` later tell which page a chunk came from, which is how the citation gets `[p.95]` |
| 49 to 57 | `csv_to_text` | Each row becomes one paragraph `"column: value; column: value"`, rows joined by blank lines | So every row is one searchable unit |
| 60 to 89 | `xlsx_to_text` | An `.xlsx` is a zip of XML files. Reads shared strings, then each row and cell, and writes the same `"column: value"` paragraphs | Avoids installing `openpyxl`. Option: use `openpyxl` or `pandas` |
| 92 to 106 | `qa_json_to_text(path, keep_cases)` | Loads the IndicLegalQA JSON, keeps only cases whose name contains a keep-word, writes `# Case name (Supreme Court, date)` then `Q: ... A: ...` | The `#` heading is picked up by `chunk.py` so each chunk is labelled with its case |
| 109 to 120 | `extract_one(entry)` | Chooses the right reader by file extension | One function the rest of the code calls |
| 123 to 136 | `main(tiers)` | For each active document: skip and report if the file is missing, extract, write `.txt`, print the size, and flag `very little text, maybe scanned` if there are under 200 characters per page | The scanned-PDF flag is how we discovered the file that needs OCR |
| 139 to 142 | `argparse` with `--tiers` | Command-line options | |

**Must-know:** scanned PDFs have no text layer; they need OCR (for example Tesseract) before they can be used. One document is excluded for this reason.

## 4.4 `clean.py`: remove noise, rebuild paragraphs

**Purpose:** "Garbage in the index means garbage in the answers." Raw PDF text has page numbers, running headers, browser print stamps, amendment footnotes, and lines broken in the middle of sentences.

| Lines | Code | What it does | Why / options |
|---|---|---|---|
| 13 to 24 | `NOISE_LINE = re.compile(...)` | Matches whole lines with no meaning: a bare page number, `Page 3 of 9`, a print stamp like `14/09/2026, 12:47`, a lone URL, `about:blank`, rule lines, `SECTION 66D` banners | `^...$` with `re.IGNORECASE` ensures the **whole line** is noise, not just a part of it |
| 27 to 31 | `FOOTNOTE` | Matches amendment footnotes such as `1. Subs. by Act 10 of 2009, s. 4 ...` | Applied only to statutes, because those footnotes are not law text |
| 34 to 36 | `NEW_ITEM` | A line that **starts** a new item: `(a)`, `12.`, `iv.`, bullets, `#` headings, `Table`, `Illustration`, `Explanation`, `CHAPTER` | Tells the paragraph builder where not to join lines |
| 39 to 42 | `_looks_like_heading(line)` | Short (80 characters or less), starts with a capital, does not end with `. , ; : ) -` | A heuristic: `Limited Liability of a Customer` is a heading, a sentence is not |
| 45 to 53 | `_repeated_lines(pages)` | Counts short lines (3 to 119 characters) that appear on many pages; those are running headers or footers. Needs at least 6 pages; threshold is `max(4, 40% of pages)` | Automatically removes a title or circular number that repeats at the top of every page, without hard-coding it |
| 56 to 80 | `_paragraphs(lines)` | Glues hard-wrapped lines into paragraphs. A blank line ends a paragraph. A `NEW_ITEM` line or a heading starts a new one. A line ending in `-` followed by lowercase is de-hyphenated (`regu-` + `lation` = `regulation`). Finally `re.sub(r"\s+", " ", p)` squeezes whitespace | A PDF breaks lines by page width, not by sentence. Without this, chunks would have cut-in-half sentences |
| 83 to 97 | `clean_pages(raw, source_type)` | Splits on `\f`, finds repeated lines, drops noise lines and (for statutes) footnotes, then builds paragraphs per page. Returns a list of pages, each a list of paragraphs | Page structure is kept so the chunk can remember its page |

**Must-know:** this is rule-based (regular expressions), not AI. That is a good thing: it is predictable and easy to explain. It is also imperfect; tables in PDFs get scrambled, which is why `curated/rbi_2017_liability_tables.txt` was **transcribed by hand** (tier 1) for the most important rule.

**Say this:** "Cleaning is not glamorous but it matters: a page number in the index is a wrong match waiting to happen."

## 4.5 `chunk.py`: cut into searchable pieces with metadata

**Purpose:** a chunk is the unit we embed, retrieve and quote. Rules that make retrieval good: (1) never cross a section boundary, (2) overlap neighbours slightly, (3) start every chunk with a header line saying where it comes from.

| Lines | Code | What it does | Why / options |
|---|---|---|---|
| 22 | `SECTION_RE = ^(\d{1,3}[A-Z]{0,2})\.\s+(.{3,160}?)\.\s?[—–-]` | Recognises a statute section start like `318. Cheating.—(1) Whoever ...` or `66D. Punishment for ... .–Whoever`. Group 1 = number, group 2 = title | Legal drafting has a very regular layout, so a regex is enough |
| 23 | `MD_HEADING_RE` | A `# Heading` line (used by the Q&A and case-study text) | |
| 26 | `CHAPTER_HEADING_RE` | Chapter titles such as `CHAPTER XVII` or `Of cheating` | They are not law text; without this they were glued to the end of the previous section as junk chunks. This was a real bug we fixed |
| 27 | `SENTENCE_SPLIT` | Split point after `. ; : ? !` followed by a capital, bracket or digit | Used only for very long paragraphs |
| 30 to 36 | `_tail_for_overlap(body)` | The last 150 characters of the finished chunk, starting at a word boundary (`find(" ")`) | The overlap never starts in the middle of a word |
| 39 | `make_chunks(entry, pages)` | The main function. `pages` is what `clean_pages` returned | |
| 41 to 43 | `is_statute`, `atomic` (synthetic rows), `keep` | Flags that change behaviour | `atomic` means one row = one chunk |
| 46 | `st = {"section": "", "title": "", "page": 1, "pieces": [], "new_len": 0, "n_in_section": 0}` | The current state: which section we are in and the text collected so far | A dictionary so the inner functions below can change it (Python closures cannot reassign outer variables without `nonlocal`) |
| 48 to 54 | `header()` | Builds `Title \| Section 318: Cheating` | The header is **inside the embedded text**, so the vector "knows" the source, and the citation can use it |
| 56 to 77 | `emit(carry)` | Finishes the current chunk: `body = "\n".join(pieces)`. Drops crumbs: minimum 40 characters for the first chunk of a section, `MIN_CHUNK_CHARS` (150) for later ones, counted on **new** text only (`new_len`), so an overlap alone never makes a chunk. Appends a dict with `id` (e.g. `bns_2023:00021`), `text` (header + body) and `metadata` (`doc_id`, `doc_title`, `source_type`, `tier`, `categories`, `section`, `section_title`, `page`). If `carry` is true, the next chunk starts with the overlap tail | The `id` is stable, so re-running ingest overwrites instead of duplicating. `categories` is stored as a comma string because ChromaDB metadata must be simple types |
| 79 to 86 | `add(piece, page)` | Adds a paragraph. If adding it would exceed 1,200 characters, first `emit(carry=True)` | A paragraph is never split unless it is longer than 1,200 on its own |
| 88 to 90 | `new_section(number, title)` | `emit(carry=False)` then reset | `carry=False` guarantees no overlap across a section boundary |
| 92 to 115 | the main loop | For each paragraph: skip chapter headings in statutes; detect a section (statute) or `#` heading (case/Q&A) and start a new section; if the statute section is not in `keep_sections`, skip; `atomic` documents emit one chunk per paragraph; a paragraph longer than 1,200 characters is split by sentence; otherwise `add` | |
| 119 to 120 | `chunk_entry(entry, raw_text)` | `make_chunks(entry, clean_pages(...))` | The one function `ingest.py` calls |
| 123 to 141 | `__main__` inspector | `python -m rag.chunk bns_2023 --section 318` prints the chunks | A debugging tool you can use live in the demo |

**Real example (from our database).** `python -m rag.chunk bns_2023 --section 318` gives 4 chunks. The first starts:

```
Bharatiya Nyaya Sanhita, 2023 | Section 318: Cheating
318. Cheating.(1) Whoever, by deceiving any person, fraudulently or dishonestly induces ...
```

and chunk 2 begins with the last words of chunk 1 (the 150-character overlap). The chunk ends with `(2) Whoever cheats shall be punished with imprisonment ... three years, or with fine, or with both.` None of it mixes with Section 319.

**Must-know:** `bns_2023` produces 39 chunks, average 989 characters, maximum 1,229, covering exactly the 13 sections we kept.

**Say this:** "We cut by legal section, not by blind character count, and each chunk carries a header so it always knows where it came from."

## 4.6 `embedder.py`: text to numbers

| Lines | Code | What it does | Why / options |
|---|---|---|---|
| 10 | `from functools import lru_cache` | Memoisation | |
| 15 to 18 | `@lru_cache(maxsize=1) def _model(): ... SentenceTransformer(config.EMBED_MODEL)` | Loads the model **once** and reuses it | Loading takes seconds and about 500 MB; doing it on every call would be unusable. The import is inside the function (lazy) because importing `sentence_transformers` is slow and the rest of the API should start instantly |
| 21 | `_IS_E5 = "e5" in config.EMBED_MODEL.lower()` | Only e5 models use prefixes | Makes the fallback MiniLM model work unchanged |
| 24 to 28 | `embed_passages(texts, batch_size=16)` | Adds `passage: ` to each text, encodes with `normalize_embeddings=True`, returns plain lists | e5 was trained with these prefixes; leaving them out lowers accuracy. Normalising to length 1 makes cosine similarity equal the dot product. `.tolist()` because ChromaDB wants Python lists |
| 31 to 33 | `embed_query(text)` | Adds `query: `, encodes one text, returns `[0]` | Questions and passages get different prefixes on purpose: it is an **asymmetric search** (short question, long answer passage) |

**Must-know:** the same model must embed documents and queries. If you change `NYAY_EMBED_MODEL`, you must rebuild the database (`python -m rag.ingest --reset`); `config.py` already gives each model its own folder so old data is not corrupted.

## 4.7 `ingest.py`: store everything in ChromaDB

| Lines | Code | What it does | Why / options |
|---|---|---|---|
| 23 | `BATCH = 64` | Embed and store 64 chunks at a time | Keeps memory small and gives progress output |
| 26 to 34 | `get_collection(reset)` | Opens a persistent ChromaDB at `config.CHROMA_DIR`. If `reset`, deletes the collection first. Creates the collection with `metadata={"hnsw:space": "cosine"}` | **Cosine distance** is the right measure for normalised embeddings. The default would be L2 (Euclidean). Choosing it here matters |
| 37 to 45 | `load_text(entry)` | Use the extracted `.txt` if present, else extract now and cache it | Saves re-reading big PDFs |
| 48 | `main(tiers, reset, only=None)` | | |
| 50 | `entries = [e for e in active(tiers) if source_path(e).exists() and (not only or e['id'] in only)]` | Active tiers, file present, optionally only the ids given by `--only` | `--only` re-indexes a single document in seconds |
| 53 to 62 | the loop | For each document: chunk it, then for each batch `col.upsert(ids=..., documents=..., metadatas=..., embeddings=embed_passages(...))`. Prints a running total and time | **upsert** = insert or overwrite by id, so re-running is safe. We compute the embeddings ourselves and pass them in (Chroma would otherwise use its own default model) |
| 63 | `Done. {col.count()} chunks ...` | | Our run: 1,787 chunks |
| 66 to 73 | CLI | `--tiers`, `--reset`, `--only` | `sys.stdout.reconfigure(encoding="utf-8")` stops Windows crashing on Hindi or ₹ characters |

**What is stored for each chunk:** an id (`bns_2023:00021`), the text, the 384-number vector, and the metadata (document, tier, categories, section, page).

**Say this:** "Ingest is repeatable and safe to re-run. Adding a new document means one line in the manifest and `--only <id>`, with no retraining."

---

# Part 5. Phase B: answering a question (line by line)

Order of reading: `retrieve.py` (search), `llm.py` (talk to the model), `prompts.py` and `answer.py` (the first, single-pass pipeline and the shared safety helpers), `agent_prompts.py` and `agent.py` (the current multi-step agent), `guide.py` (practical help without AI), `cache.py`, `ask.py` (the API).

## 5.1 `retrieve.py`: hybrid search

**Purpose:** given a question, return the best chunks, each with a score and enough metadata for a citation.

### Constants and the collection

| Lines | Code | What it does | Why / options |
|---|---|---|---|
| 16 to 25 | imports: `math`, `re`, `Counter`, `defaultdict`, `lru_cache`, `chromadb`, `numpy` | `numpy` is used once, for a dot product | |
| 27 | `RRF_K = 60` | The constant in `1 / (60 + rank)` | 60 is the standard value from the original RRF paper. Larger = ranks matter less, smaller = the top ranks dominate |
| 28 | `POOL = 6` | Each ranker returns its top `k * 6` candidates before merging | If we asked each ranker for only `k`, a chunk ranked 7th by one and 2nd by the other could be missed |
| 31 to 32 | `SOURCE_WEIGHT = {"statute": 1.0, "regulation": 1.0, "procedure": 1.0, "govt_release": 1.0, "case_law": 0.85, "case_study": 0.8, "research": 0.7, "textbook": 0.7, "synthetic": 0.5}` | **Authority prior.** The RRF score of a chunk is multiplied by its source weight | When a rule and a judgment about it both match, show the rule first. A court case is one past event, not the general rule. Synthetic data is half-weighted |
| 34 to 36 | `STOPWORDS = set("""a an and are ...""".split())` | Common words ignored by keyword search | Words like "the" appear everywhere and carry no signal. A `set` makes the lookup fast |
| 39 to 42 | `@lru_cache(maxsize=1) def _collection()` | Opens the ChromaDB collection **once** | A cached "singleton"; opening the database on every request would be wasteful |

### Vector search (meaning)

| Lines | Code | What it does | Why |
|---|---|---|---|
| 46 to 48 | `_collection().query(query_embeddings=[vec], n_results=n, where={"tier": {"$in": list(tiers)}}, include=[...])` | Asks ChromaDB for the `n` nearest chunks, **only among the allowed tiers** | `where` is a metadata filter done inside the database. It is how tier 3 stays out of default searches |
| 50 to 51 | list comprehension `{"id": i, "text": d, "score": round(1 - dist, 4), **m}` | Turns Chroma's parallel lists into one dict per hit. `score = 1 - distance` = cosine similarity. `**m` spreads the metadata (doc_id, section, page, ...) into the same dict | Chroma returns lists of lists (one per query); `[0]` takes the first and only query |

### Keyword search (BM25), written by hand

| Lines | Code | What it does | Why / options |
|---|---|---|---|
| 55 to 65 | `_tokens(text)` | Lowercase, keep runs of `[a-z0-9]`, drop stopwords and 1-letter words, then a **tiny stemmer**: strip `ing`, `ed`, `es` or `s` if at least 4 letters remain, so `cheating`, `cheats`, `cheated` all become `cheat` | Without stemming, "cheated" in the question would not match "cheating" in the law. It is crude on purpose. It is applied the same way to documents and queries, so mismatches cancel out. Better options: NLTK Porter stemmer, spaCy lemmatiser |
| 68 to 72 | `class _BM25: def __init__(self, k1=1.5, b=0.75)` | Loads **every** chunk text from the database | A few thousand chunks fit in memory easily; no separate keyword database is needed |
| 75 | `self.postings = defaultdict(list)` | An **inverted index**: for each word, the list of `(chunk number, how many times)` | The same idea as the index at the back of a book |
| 77 to 81 | loop over documents: `tf = Counter(_tokens(doc))`, store the length, add to postings | Counts word frequencies per chunk | `tf` = term frequency |
| 82 to 83 | `self.avg`, `self.n` | Average chunk length and number of chunks | Needed for the length normalisation |
| 85 to 97 | `top(self, query, n, tiers)` | For each distinct query word found in the index: `idf = log(1 + (N - n_t + 0.5) / (n_t + 0.5))`, and for each chunk containing it add `idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len / avg))`. Sort by total, keep only allowed tiers, return top `n` | **idf**: a word found in few chunks ("personation") is worth more than one found in many. **tf saturation** (`k1`): the 10th occurrence adds less than the 2nd. **length norm** (`b`): a long chunk is not unfairly favoured. BM25 is the standard formula behind Elasticsearch and Lucene |
| 97 | `"score": None` | Keyword hits have no cosine score yet | Filled in later by `_fill_scores` |
| 100 to 102 | `_bm25()` cached | Built on the first search, then reused | First query is a little slower; that is why `main.py` warms up |

### The public `search()` function

| Lines | Code | What it does | Why |
|---|---|---|---|
| 106 to 108 | `_in_category(hit, category)` | True if the chunk's categories include the wanted one, **or** `"general"` | General documents (Jan Vishwas, textbooks) are always eligible |
| 111 to 117 | `_fill_scores(hits, vec)` | For hits that came only from the keyword search, fetch their stored embeddings and compute `np.dot(vec, emb)` | So every result has a comparable score for the UI. Because vectors are normalised, dot = cosine |
| 120 | `def search(query, k=TOP_K, category=None, tiers=(1, 2), mode="hybrid", fallback_below=None)` | Parameters: how many, which scope, which tiers, vector-only or hybrid, optional tier-3 fallback | |
| 129 | `vec = embed_query(query)` | Question to 384 numbers | |
| 130 to 132 | `pool = k * POOL; vector = _vector_hits(vec, pool, tiers); rankings = [vector]` | First ranked list | |
| 133 to 134 | `if mode == "hybrid": rankings.append(_bm25().top(query, pool, tiers))` | Second ranked list | `mode="vector"` is kept so we can measure the difference (used by `retrieve_test.py`) |
| 135 to 136 | `if category: rankings = [[h for h in r if _in_category(h, category)] for r in rankings]` | Filter both lists by category | Note: this filters **after** the pool is taken, so a narrow category can leave fewer than `k` results |
| 138 to 143 | RRF loop: `fused[h["id"]] += SOURCE_WEIGHT.get(h["source_type"], 0.7) / (RRF_K + rank)`; `by_id.setdefault(...)`; sort; take top `k` | Each ranker adds `weight / (60 + rank)` for every chunk it lists. A chunk in both lists gets both contributions | **This is the whole hybrid trick, in four lines.** The source weight is the only change from textbook RRF |
| 145 to 147 | `fallback_below`: if the best vector score is under the threshold, also fetch from tier 3 and append | Optional safety net for obscure questions | Off by default; the agent does not use it |
| 148 to 149 | `_fill_scores(hits, vec); return hits` | | |
| 152 to 159 | `citation(hit)` | Builds `Bharatiya Nyaya Sanhita, 2023, Section 318 (Cheating) [p.95]` from metadata | **The model never writes this.** That is why citations cannot be hallucinated |

**Must-know (these are the points people ask about):**
1. The final order is by **RRF score, not by cosine score**. A result with a lower printed score can be ranked higher because the keyword search also liked it. In our run for "customer liability unauthorised electronic banking transaction" the scores printed were 0.9176, 0.9193, 0.9206, 0.9152 for the top four, in rank order, not in score order.
2. Vector search finds meaning, BM25 finds exact words, RRF merges only their **ranks** (so their scales never need comparing), and the authority weight pushes statutes and RBI rules above case law.
3. Measured result: hit@5 went from 72% (meaning only) to 86% (hybrid + weights) on the 29 covered test questions.
4. Search quality depends on the **query wording**. See the worked example in Part 6: the raw question pulled up court cases; the legal-term query found the RBI circular. That is exactly why the agent's UNDERSTAND step writes its own search queries.

**Say this:** "Our search runs two different rankers and merges them with a simple rank-based formula, then gives rules more weight than court cases, because a rule is the law and a case is one example."

## 5.2 `llm.py`: talking to the local model

**Purpose:** a thin client for Ollama's HTTP API using only the Python standard library (no `requests`, no SDK).

| Lines | Code | What it does | Why / options |
|---|---|---|---|
| 13 to 14 | `class LLMUnavailable(Exception)` | Our own error type for "Ollama is down or the model is missing" | The caller can catch exactly this and fall back (show sources only) instead of crashing |
| 17 to 27 | `_post(path, payload, timeout)` | Builds a `urllib.request.Request` with the JSON body and `Content-Type: application/json`, sends it, parses the JSON reply. HTTP errors and network errors are re-raised as `LLMUnavailable` with a short message | `raise ... from e` keeps the original error for debugging. Alternatives: `requests` or `httpx` (nicer but another dependency), the official `ollama` Python package |
| 30 to 37 | `is_available()` | Calls `GET /api/tags` (the list of installed models) with a 3 s timeout and checks `LLM_MODEL` is in it (also tries `model:latest`) | Used by `/api/ask/status` for a health check on the demo screen. Any exception means "not available" |
| 40 to 43 | `warm_up()` | Sends a 1-token chat so the model is loaded into RAM now | First real call otherwise takes about 45 s. The comment says it must use the same `num_ctx` and `num_thread` as real calls, otherwise Ollama would reload the model |
| 46 | `chat(messages, schema=None, temperature=0.1, max_tokens=700, timeout=None)` | The one function the rest of the code uses | |
| 52 to 58 | the `payload` dict | `model`, `messages`, `stream: False` (wait for the full reply), `keep_alive: "30m"`, and `options`: `temperature`, `num_predict` (max tokens to write), `num_ctx: 4096` (context window) | `num_ctx` bigger = more memory and slower; 4,096 is enough for four 1,000-character sources |
| 59 to 60 | `if config.LLM_THREADS: payload["options"]["num_thread"] = ...` | Only send the thread count if set | Changing it forces a reload, so it is opt-in |
| 61 to 62 | `if schema: payload["format"] = schema` | **Structured output.** Ollama restricts generation so the reply must match the JSON schema | The single most useful trick for small models: we get valid JSON with the fields we need |
| 63 to 64 | `if config.LLM_MODEL.startswith(("qwen3", "deepseek-r1")): payload["think"] = False` | Reasoning models write a long hidden "thinking" section first; turn that off | On a CPU it would add a minute or more |
| 65 to 66 | `data = _post("/api/chat", payload, timeout or config.LLM_TIMEOUT); return data["message"]["content"]` | Returns just the text | |

**Must-know:** "local" means the model runs inside the Ollama process on the same machine at `127.0.0.1:11434`. Nothing is sent over the internet. The speed limit on our laptop is generating about 10 to 14 tokens per second, and **reading** the prompt also costs time on a CPU, which is why we pass only four short sources.

**Say this:** "Ollama gives us a local web API for the model. Our client is 66 lines, forces structured JSON, keeps the model warm, and fails gracefully if the model is off."

## 5.3 `prompts.py`: the single-pass prompts

The first version of the pipeline (still available with `NYAY_AGENT=0`).

| Lines | What it does | Why |
|---|---|---|
| 5 to 15 `SYSTEM` | The rulebook: (1) use ONLY the numbered SOURCES, (2) never mention a section, amount, time limit or phone number unless it is in the SOURCES, (3) if not enough, set `answerable` false and leave `steps` empty, (4) plain English even for Hindi or Hinglish questions, (5) 2 to 4 short sentences plus 2 to 5 steps, (6) rules come first, court cases only "in one court case", (7) list `used_sources`, (8) legal information, not legal advice | Each rule is there because of a failure we saw: invented sections (rule 2), guessing (3), gibberish when asked to reply in Hinglish (4, a real bug), treating a case as the general rule (6) |
| 17 to 26 `ANSWER_SCHEMA` | JSON schema: `answerable` (bool), `answer` (string), `steps` (list of strings), `used_sources` (list of ints); all required | Forces the shape of the reply |
| 29 to 35 `build_context(hits, citation)` | For each hit: `[1] <citation>\n<body>`. Removes the header line (`split("\n", 1)[-1]`) and cuts to `CONTEXT_CHARS` (1,000) | **Numbering** lets the model say "I used source 2". Cutting protects the context window and speed |
| 38 to 42 `answer_messages` | Two messages: system = rules, user = `SOURCES ... QUESTION ...` | Sources before the question: models answer better when they have read the facts first |
| 46 to 52 `REWRITE_SYSTEM` and `rewrite_messages` | Asks the model to turn a lay question into a short legal search query (max 25 words) using the terms documents use ("unauthorised electronic banking transaction", "cheating by personation", ...). "Never add products, documents or facts the user did not mention" | Fixes the **vocabulary gap**: the user says "money taken without my OTP", the RBI circular says "unauthorised electronic banking transaction". The last sentence exists because an early version leaked the example word "Aadhaar" into unrelated searches |

## 5.4 `answer.py`: the first pipeline and the shared safety helpers

`answer_question()` is the original single-pass flow. The agent reuses several of its helpers (`_base`, `_dedupe`, `_parse_json`, `_remove_unsupported_sections`, `format_citation`, `HELPLINE`, `DISCLAIMER`).

| Lines | Code | What it does | Why / options |
|---|---|---|---|
| 20 to 22 | `HELPLINE` and `DISCLAIMER` constants | Fixed text for 1930, `cybercrime.gov.in`, and "general legal information, not legal advice" | The model never writes phone numbers; ours are hard-coded and verified |
| 25 to 31 | `ACT_SHORT`, `TYPE_LABEL` | Short badge names ("BNS 2023") and friendly type labels | UI readability |
| 35 to 39 | `_shorten(title, limit=56)` | Cut at a word boundary and add an ellipsis | |
| 42 to 54 | `format_citation(hit)` | Shapes a hit into `{section, act, description, doc_id}` for the frontend `CitationBadge`. Three cases: a statute section; a case-law Q&A (labelled by case name); anything else (title + page) | Built only from metadata, never from model text |
| 57 to 64 | `_dedupe(citations)` | Remove repeated (section, act) pairs | |
| 67 to 75 | `_parse_json(raw)` | Try `json.loads`; if it fails, find the first `{...}` with a regex and try that; else `None` | Belt and braces, even though the schema normally guarantees valid JSON |
| 78 to 84 | `_rewrite(question)` | Calls the model with temperature 0.0, 60 tokens, 60 s timeout. **Any failure returns `""`** | The pipeline must work even if the rewrite fails |
| 87 | `SECTION_REF = re.compile(r"\bsection\s+(\d+[A-Z]{0,2})", re.I)` | Finds "Section 318" or "section 66D" | |
| 90 to 103 | `_remove_unsupported_sections(text, allowed_context)` | Splits text into sentences; for each "Section N" mentioned, checks that N appears in the allowed source text as a section reference (`Section ... N`) or at the start of a line (`N.`). A bare number elsewhere (a page, an amount, a year) does **not** count. Sentences with a section not found are **dropped**. Returns `(kept text, number dropped)` | **Rule-based anti-hallucination.** Small models invent plausible section numbers; for legal text that must never reach a user. Limitation: it only checks that the number exists in the source, not that the model used it correctly (we saw a real PMLA section misapplied from SOP text) |
| 106 to 113 | `_merge(first, second, k)` | RRF over two lists with weight 1 | Same idea as `retrieve.search`, and the same code appears as `_fuse` in `agent.py` (duplicate code, a clean-up opportunity) |
| 116 to 120 | `_base(mode, query, hits)` | The empty response template with `mode`, `answer`, `steps`, `citations`, `helpline`, `disclaimer`, `query_used`, `warnings`, `sources` (n, citation, score, doc_id) | One consistent shape so the frontend never has to guess |
| 124 to 134 | start of `answer_question` | Optional rewrite; search with the user's own words **and** with the rewrite, then merge | "So a bad rewrite cannot hurt" (the user's own words always take part) |
| 136 to 140 | no hits | Returns mode `"no_answer"` with the helpline | Honest "I can't" |
| 142 to 151 | `build_context`, then `llm.chat(...)` with `ANSWER_SCHEMA`; `except LLMUnavailable` | Returns mode `"retrieval_only"` with the best provisions | Graceful degradation: no model still means useful output |
| 153 to 159 | unparseable output | `retrieval_only` with a warning | |
| 161 to 172 | safety checks | `allowed = " ".join(h["text"] for h in hits)`, run `_remove_unsupported_sections` on the answer and on every step, count drops, add a warning | |
| 174 to 179 | `answerable` false or empty answer | `no_answer` with a referral to a lawyer or the District Legal Services Authority | |
| 181 to 185 | success | `used` = valid source numbers the model listed; `chosen = [hits[n-1] ...] or hits[:3]`; citations from those only | Only sources the model actually relied on are shown |

**The three modes** (what the UI shows):

| `mode` | Meaning |
|---|---|
| `llm` | The local model wrote the answer from retrieved sources |
| `no_answer` | The sources did not cover the question; we say so, show the helpline, and do not guess |
| `retrieval_only` | The model is down or its output was unusable; we show the relevant provisions only |

## 5.5 `agent_prompts.py`: one small job per step

**Why an agent?** A 3B model does badly when one prompt asks it to understand, search, apply rules and write. It does well on one short, single-purpose task. So we split the work into **understand**, **compose** and **verify**, each with its own schema.

### Step 1 prompt: UNDERSTAND (lines 8 to 39)

The model reads the chat and returns JSON with:

| Field | Meaning | Why |
|---|---|---|
| `in_scope` | Is this about financial fraud, a bank/UPI/card/loan problem, or the law around it? | Refuse general knowledge, tax, chit-chat |
| `category` | `banking_fraud`, `upi_fraud`, `loan_fraud`, `other` | Used as the search filter |
| `situation` | One plain sentence; "Do not invent details" | Shown in the trace and given to the writer |
| `shared_credentials` | yes / no / unknown (OTP, PIN, password, CVV, screen-sharing app) | **Changes who bears the loss** under the RBI circular |
| `told_bank` | `within_3_days`, `4_to_7_days`, `after_7_days`, `not_yet`, `unknown` | **Changes the liability amount**: zero, capped, or per bank policy |
| `money_lost` | yes / no / unknown | Decides if we add the "how to report and freeze" search |
| `search_queries` | 2 or 3 formal-term queries | Fixes the vocabulary gap |
| `missing_info` | Up to 2 questions, only if the answer changes the advice | Source of the follow-up question |

`UNDERSTAND_SCHEMA` uses `enum` for the fixed-choice fields, so the model cannot output a value we do not handle. `understand_messages(question, history)` (lines 36 to 39) includes only the **last 6 messages**, each cut to 600 characters, to protect the context window and speed.

### Step 3 prompt: COMPOSE (lines 43 to 83)

The key rules (read them aloud in the presentation):
1. Answer from the SOURCES first. Apply the user's FACTS: if a rule depends on a fact that is unknown, state each outcome briefly. Asking a follow-up is an addition to the answer, **never a replacement**.
2. **Every point and step must name the one source number that supports it.**
3. Never mention a section, amount, time limit, phone number or website unless it is in the SOURCES.
4. Rules first; a court case only as "in one court case ...".
5. Not enough in the sources? `answerable: false`, empty lists.
6. Plain English, whatever language the user used.

`COMPOSE_SCHEMA` makes `answer_points` and `steps` lists of `{text, source}` objects. This per-claim source number is what the verifier uses.

`facts_block(u)` (71 to 78) turns the understood fields into readable lines, for example `told_bank = "within_3_days"` becomes "told the bank the same day or within 3 working days". Models follow plain sentences better than codes. It also appends the **scenario note** (see `guide.py` below) when the kind of fraud changes who bears the loss.

### Step 4 prompt: VERIFY (lines 87 to 103)

A "strict fact-checker". For each numbered claim it sees the cited source text and must mark the claim **not supported** if it reverses who is liable, applies a rule to a situation the source does not describe, states a number, deadline, section or website the source does not contain, or adds details. Output: `{"verdicts": [{"id": 1, "supported": true}, ...]}`.

## 5.6 `agent.py`: the five-step agent (the heart of the system)

Imports a lot from `answer.py` so both pipelines produce the **same response shape**.

| Lines | Code | What it does | Why / options |
|---|---|---|---|
| 28 to 29 | `MAX_QUERIES = 3`; `REPORT_QUERY = "how to report cyber financial fraud helpline 1930 ..."` | Cap on model-written queries; a fixed query that fetches the reporting procedure | Prevents too many slow searches; guarantees the reporting SOP is retrieved whenever money was lost |
| 32 to 39 | `_fuse(rankings, k)` | RRF over any number of ranked lists | A chunk found by several queries rises |
| 42 to 49 | `_clean_claims(items, n_sources)` | Keeps only well-formed `{text, source}` where `source` is an integer between 1 and the number of sources | **Never trust model output**, even with a schema: a source number of 9 when there are 4 sources would crash `hits[8]` |
| 52 to 55 | `run_agent(question, category=None, history=None, on_event=None, verify=None)` | The entry point. `on_event` is a callback for live progress | `verify` can override the config switch (used by the evaluator) |
| 57 to 60 | `step(name, detail)` | Appends `{step, detail, seconds}` to the trace and calls `on_event` | The **trace** is what the UI shows as "Reading your situation... Searching... Fact-checking..." and is a great live demo |

**Step 1: UNDERSTAND (lines 64 to 90)**

| Lines | What happens | Why |
|---|---|---|
| 66 to 68 | LLM call 1 with `UNDERSTAND_SCHEMA`, `max_tokens=380`, `timeout=120`, parsed with `_parse_json(...) or {}` | Short output = fast. `or {}` means a parse failure does not crash |
| 69 to 76 | `except llm.LLMUnavailable`: fall back to plain `search(...)` and return `retrieval_only` | Never a blank error page |
| 77 | `u.setdefault("in_scope", True)` | If the field is missing, assume in scope rather than refuse wrongly |
| 79 | `u["scenario_note"] = scenario_note(" ".join(all user messages + question))` | **Rule-based override.** If the user *approved* the payment themselves (prize SMS, QR scan, investment scheme), RBI's unauthorised-transaction protection may not apply. The small model kept wrongly promising refunds, so a regex in `guide.py` adds a warning note that is passed to the writer |
| 81 to 87 | `if not u["in_scope"]`: return `no_answer` with a polite scope statement and the helpline | |
| 90 | `cat = category or (u.get("category") if u.get("category") != "other" else None)` | A category chosen in the UI wins; otherwise use the model's guess, but ignore "other" |

**Step 2: SEARCH (tool use, lines 93 to 107)**

| Lines | What happens | Why |
|---|---|---|
| 93 | `queries = [... for q in u.get("search_queries", []) if isinstance(q, str) and q.strip()][:MAX_QUERIES]` | Validate and cap |
| 94 to 95 | `if u.get("money_lost") == "yes" and REPORT_QUERY not in queries: queries.append(REPORT_QUERY)` | Add the reporting search when money was lost |
| 96 | `all_queries = [question] + queries` | **The user's own words always participate**, so a bad model-written query cannot hurt |
| 98 to 100 | `for q in all_queries: rankings.append(search(q, k=4, category=cat))` | The tool call, once per query (up to 5) |
| 101 | `hits = _fuse(rankings, config.CONTEXT_K)` | Merge into the best 4 |
| 103 to 107 | no hits: `no_answer` | |

**Step 3: COMPOSE (lines 110 to 125)**

| Lines | What happens |
|---|---|
| 111 | `context = prompts.build_context(hits, citation)`: numbered sources |
| 113 to 114 | LLM call 2 with `COMPOSE_SCHEMA`, `max_tokens=800` |
| 115 to 120 | model went away mid-way: return `retrieval_only` |
| 122 to 123 | `points`, `steps_` = `_clean_claims(...)` |
| 124 to 125 | `res = _base("llm", " \| ".join(all_queries), hits)` and attach `facts` and `trace` |

**Step 4: VERIFY (lines 128 to 160): two layers**

| Lines | What happens | Why |
|---|---|---|
| 128 to 129 | Number every claim (`id`) and label its `kind` (`point` or `step`) | The verifier answers per id |
| 131 to 135 | **Layer (a), rule-based:** for each claim, `_remove_unsupported_sections(c["text"], hits[c["source"] - 1]["text"])`. A "Section N" must exist in the **cited** source, not just in any source. If not, mark `drop` | Stricter than the single-pass check |
| 136 to 153 | **Layer (b), model-based:** LLM call 3 with `VERIFY_SCHEMA`; builds `ok = {id: supported}`. The rule: **"With a working verifier, a claim it did not explicitly approve is not shown"** (`ok.get(id) is not True`) | Default-deny. If the verifier fails entirely, the answer is still shown with a warning "claims could not be fact-checked" rather than blocking everything |
| 154 to 156 | Add a warning and a trace line with the number removed | Transparent to the user |
| 158 to 160 | `keep`, `kept_points`, `kept_steps` | |

**Step 5: ASSEMBLE and FOLLOW-UP (lines 163 to 188)**

| Lines | What happens | Why |
|---|---|---|
| 163 to 166 | `follow_up = data.get("follow_up_question")`, else the first `missing_info` question | One question that would change the advice (for example "How soon did you tell your bank?") |
| 168 to 175 | Model said answerable but **no point survived** checking: return `retrieval_only` with the top provisions and "I could not write a reliable summary" | Better than wrongly claiming the documents contain nothing |
| 177 to 182 | `not answerable`: `no_answer` with helpline and referral to a lawyer or DLSA | |
| 184 to 187 | Success: answer = kept points joined; steps = kept steps (max 5); citations only from sources that **survived** checking; trace `done` with total seconds | |

**Cost of one question:** 3 LLM calls (understand, compose, verify), up to 5 searches (each embeds the query once and runs BM25), plus regex checks. That is why it takes 40 to 75 seconds on this CPU, and why turning off `NYAY_VERIFY` saves roughly one call.

## 5.7 `guide.py`: practical help written by us, not by the AI (579 lines)

Why it exists: the small model's extra "steps" were generic repeats. Real victims need accurate, complete and fast instructions that also work when the model is offline.

| Part | What it does |
|---|---|
| Contacts (`C_1930`, `C_PORTAL`, `C_BANK`, `C_POLICE`, `C_OMBUDSMAN`, `C_NPCI`, `C_SANCHAR`, `C_TELCO`, `C_SEBI`, `C_112`) | Each has `name`, `how` and `when` |
| `RULES` (list of regexes) | Decides the **scenario** from the user's words: `remote_access`, `sim_swap`, `loan_app`, `task_investment`, `upi_receive_trick`, `card_fraud`, `phishing_link`, `otp_vishing`, `upi_paid_scam`, `unauthorised_debit`. **Order matters**: specific rules come first and the first match wins |
| `NEGATED` | "I did **not** share any OTP" must not look like an OTP scam; negated words are removed first |
| `SCENARIOS` | Per scenario: explanation, ordered steps, documents to keep, contacts, key information, which letter to use |
| `scenario_note()` | If the scenario is `upi_paid_scam`, `upi_receive_trick` or `task_investment` (the user approved the payment), return `AUTHORISED_NOTE` to stop the model promising a refund |
| `_adapt_steps()` | Rewrites the "tell the bank" step using the facts: within 3 days, 4 to 7 days, after 7 days, or no money lost |
| `_merge_steps()` | Our steps first; add the AI's extra step only if it is not a repeat (word overlap under 50%) |
| `_police_letter`, `_bank_letter_unauthorised`, `_bank_letter_authorised` | Ready-to-send complaint letters filled with the user's own words |
| `build_guide(question, facts, llm_steps)` | Returns `None` if not about fraud; else the scenario guide with title, explanation, steps, contacts, documents, key info and letters |

**Must-know:** the **AI explains the user's legal position** from the sources; **our rule-based guide gives the checklist**. In `ask.py`, `result["steps"] = guide["steps"]`. This division is a design decision worth presenting.

## 5.8 `cache.py`: instant answers for the demo chips

| Lines | What it does | Why |
|---|---|---|
| 15 to 23 | `CACHE_FILE`, `CHIP_QUESTIONS` (the four suggestion chips on the Ask Nyaya page) | Demo questions answer instantly |
| 26 to 27 | `_key(question)` lowercases and squeezes spaces | Tolerant matching |
| 37 to 42 | `get(question, category, history)` returns a stored answer **only for a first message with no history and no category**, and only if the cache is on | A cached answer must never be used for a follow-up |
| 45 to 57 | `build()` runs the real agent on each chip and stores only results with `mode == "llm"` and `answerable` | **Read the file before demoing.** It is a snapshot; rebuild after changing documents, prompts or the model |

Be open about it in the presentation: "The four example chips are pre-computed by the same agent so the demo is instant. Anything you type goes through the full agent live."

## 5.9 `app/routers/ask.py`: the API

| Lines | Code | What it does | Why / options |
|---|---|---|---|
| 22 | `MAX_HISTORY_TURNS = 12` | Cap the chat history sent to the agent | |
| 25 to 34 | Pydantic models `ChatTurn`, `AskRequest` | `message` 1 to 1,500 characters (min 1 on purpose: answers to follow-ups are often "2" or "no"); `history`; optional `category` limited to the three allowed values | Validation happens before our code runs; a bad request gets a clear 422 |
| 37 to 100 | Response models (`Citation`, `Helpline`, `SourceRef`, `TraceStep`, `Guide`, `AskResponse`) | The exact shape returned. `mode` is a `Literal["llm", "no_answer", "retrieval_only"]` | The frontend can rely on it; FastAPI also generates documentation |
| 103 to 131 | `_answer(req, on_event)` | Imports RAG components lazily (503 if not installed); checks the cache; else runs the agent (or the old pipeline when `USE_AGENT` is off); then builds the guide and replaces `steps` | Lazy import keeps login fast even if RAG is not set up. Two catches: `ImportError` and a generic `Exception` (for example the database not built) both become HTTP 503 |
| 134 to 139 | `@router.post("/ask")` with `Depends(get_current_user)` | **Registered users only** (401 without a token). Plain `def`, not `async def` | FastAPI runs a plain `def` in a worker thread, so the slow model call does not freeze other requests such as login |
| 142 to 171 | `/ask/stream` | Server-Sent Events: a worker thread runs `_answer` and pushes `step` events into a `queue.Queue`; the response generator yields them as `event: step`, then `event: result` (or `error`), then ends on `None`. Headers `Cache-Control: no-cache` and `X-Accel-Buffering: no` | The browser shows live progress for a 60-second job. Alternatives: WebSockets (more complex), polling (wasteful) |
| 174 to 187 | `/ask/status` | Reports `knowledge_base`, `chunks`, `llm_running`, `llm_model` | A one-glance health check before a demo |

Also `main.py` runs a warm-up at startup (`search("warm up", k=1)` and `llm.warm_up()`), so the first user does not wait for the database, the embedding model and the LLM to load.

---

# Part 6. One question, start to finish

The retrieval results in this walkthrough are **real output from our database**. The model's JSON is shown in its typical shape and is **illustrative** (wording varies from run to run).

**User types:** "I shared my OTP with a fake bank caller and Rs 50,000 was debited. I told my bank the next day. Who pays?"

## Step 0. Browser to API
`AskNyaya.jsx` sends `POST /api/ask/stream` with the message, the earlier chat turns, and the sign-in token. `get_current_user` rejects the request with 401 if there is no valid token. The cache is skipped because this is not one of the four chip questions.

## Step 1. UNDERSTAND (LLM call 1)
Prompt: the planner rules plus the message. The reply is forced into the schema:

```json
{ "in_scope": true, "category": "banking_fraud",
  "situation": "A caller posing as the bank got the user's OTP and Rs 50,000 was debited.",
  "shared_credentials": "yes", "told_bank": "within_3_days", "money_lost": "yes",
  "search_queries": ["customer liability unauthorised electronic banking transaction",
                     "cheating by personation", "negligence of customer sharing OTP"],
  "missing_info": [] }
```

Then `scenario_note()` runs a regex on the words; `otp_vishing` does not trigger the "user approved the payment" warning, so the note stays empty.

## Step 2. SEARCH (tool call, up to 5 searches)
Because `money_lost = "yes"`, the fixed reporting query is added. Searches: the raw question, the three model queries, and `REPORT_QUERY`.

**Why queries matter: real results from our database (category `banking_fraud`).**

| Query | Top results |
|---|---|
| The raw question (long, lay wording), meaning-only **and** hybrid | Court cases first: Awadhesh Singh v. RBI, Hare Ram Singh v. RBI, Jaiprakash Kulkarni v. Banking Ombudsman. **The RBI liability circular is not in the top 5** |
| `customer liability unauthorised electronic banking transaction` | **RBI Circular 2017: Customer Protection - Limiting Liability** (twice), plus the co-operative-banks version (twice) |
| `cheating by personation` | BNS Section 319 (Cheating by personation), IT Act Section 66D, BNS Section 318 (twice) |
| `how to report cyber financial fraud helpline 1930 ...` | SOP for NCRP-CFCFRMS (pages 19, 16, 9, 15) |

**The lesson for the presentation:** the user's everyday wording ("without my OTP", "who pays") does not match the legal vocabulary ("unauthorised electronic banking transaction", "customer liability"). The model-written queries bridge that gap. That is the strongest justification for having an agent rather than a plain search box.

`_fuse` merges the five ranked lists with RRF and keeps the best 4, for example: the RBI circular (liability table), BNS 319, IT Act 66D, and the NCRP SOP.

## Step 3. COMPOSE (LLM call 2)
The user message is: `FACTS` (readable lines such as "told the bank the same day or within 3 working days", "Shared OTP: yes"), numbered `SOURCES`, and the `USER MESSAGE`.

```json
{ "answerable": true,
  "answer_points": [
    {"text": "Because you shared your OTP, the bank may treat this as customer negligence.", "source": 1},
    {"text": "Under the RBI circular, ... until you reported it, and the bank bears the loss after reporting.", "source": 1}],
  "steps": [
    {"text": "Report the fraud on 1930 or cybercrime.gov.in.", "source": 4}],
  "follow_up_question": "" }
```

## Step 4. VERIFY
- **(a) regex:** any "Section N" in a claim must exist in the **cited** source. A claim mentioning "Section 420" that source 1 does not contain is dropped.
- **(b) LLM call 3:** each claim and its source text go to the fact-checker; only claims it explicitly marks `supported: true` survive.

## Step 5. Assemble
Answer = surviving points joined. Citations = only the sources that survived. `guide.build_guide()` then detects the scenario (`otp_vishing`), adapts the "tell the bank" step to "within 3 working days", keeps the "you shared an OTP" negligence note (because `shared_credentials = "yes"`), and adds contacts (1930, bank nodal officer, police, Ombudsman) and two ready-to-send letters. The response includes a **trace** (timings below are illustrative):

```
understand  Reading your situation                       0.4s
understand  Situation: A caller posing as the bank ...   14s
search      Searching legal documents: "..."             (x4-5)
search      Found 4 relevant passages
compose     Writing the answer from the sources
verify      Fact-checking each claim against its source
done        Answer ready in 58s
```

The browser receives these as live Server-Sent Events, then the final result with answer, steps, citation badges, contacts and letters.

---

# Part 7. Safety, testing, honest limits

## 7.1 The seven safety layers (one slide)

| # | Layer | Where | What it stops |
|---|---|---|---|
| 1 | Authorised sources only, tiers, exclusions, synthetic data kept out | `manifest.py` | Unreliable or invented documents |
| 2 | "Use ONLY the sources" prompt, low temperature, JSON schema | `prompts.py`, `agent_prompts.py`, `llm.py` | Free-form invention, malformed output |
| 3 | Scope check (`in_scope`) | UNDERSTAND step | Off-topic answers |
| 4 | Per-claim source number, validated | `_clean_claims` | Claims with no source, bad source numbers |
| 5 | Section-number check against the cited source | `_remove_unsupported_sections` | Invented sections |
| 6 | LLM fact-check, default-deny | VERIFY step | Reversed liability, rules applied to the wrong situation |
| 7 | Honest fallbacks: `no_answer`, `retrieval_only`, hard-coded helpline, disclaimer, citations from metadata | `answer.py`, `agent.py` | Silent guessing, crashes, fake citations |

Plus: a **rule override** (`AUTHORISED_NOTE`) for cases where the model wrongly promises a refund, and **graceful degradation** when Ollama is down.

## 7.2 How we measured it

| Test | File | What it measures | Result |
|---|---|---|---|
| Retrieval quality | `retrieve_test.py` | 34 questions with expected documents or sections. `hit@k` = an expected source is in the top k. Five "gap" questions are about documents we do not have yet and are reported separately | hit@5: **72%** meaning-only, **86%** hybrid, on the 29 covered questions |
| Pipeline logic | `test_answer.py` | 10 tests using a **fake LLM**: no invented sections reach the user, honest refusals, offline fallback | 10/10 |
| Answer facts | `agent_eval.py` | 11 scenarios. A scenario passes only if the answer **must** contain the right facts (for example "zero liability" when reported the same day, "10,000" for a 5-day report), **forbids** known wrong claims, **cites** an expected document, or **refuses** when out of scope | Old single-pass pipeline: **7/11**, 56 s average. Run `python -m rag.agent_eval --agent` to record the agent's score |

The expected facts in `agent_eval.py` were checked against the text of our own documents (RBI 2017 circular, IT Act 66C and 66D, the NCRP SOP).

## 7.3 What to say about limits (use this wording)

- **Retrieval, citations and safety checks work well.** The weak link is the 3B model's written summary: in our real-model test it sometimes muddled or inverted liability rules, and once applied a PMLA section from SOP text to a loan question (it passed the section check because the number was in the source). That is why the verifier exists and why the checklist is written by us.
- **Speed:** 40 to 75 seconds per question on a CPU-only 8 GB laptop. With a GPU or a smaller context it would be seconds. The chip questions are pre-computed for the demo.
- **Test size:** 29 retrieval questions and 11 answer scenarios are small. Treat the numbers as indicative.
- **Coverage gaps:** documents not yet collected: RBI Digital Lending Directions, RBI Ombudsman Scheme 2021, NPCI UPI dispute process, the real KYC Master Direction, and an OCR pass for one scanned paper.
- **Rule-based parts are brittle:** the scenario detector is a list of regexes; unusual wording can fall to the generic guide.
- **Not legal advice.** Every answer carries a disclaimer and a referral path (1930, cybercrime.gov.in, District Legal Services Authority).

## 7.4 Next steps you can propose

1. Collect the missing documents and re-run `python -m rag.ingest --reset`.
2. Try a larger model (7B) or GPU for quality and speed; the code only needs `NYAY_LLM_MODEL`.
3. Add a re-ranker (a cross-encoder) after retrieval for better ordering.
4. Record the agent's evaluation score and grow the test set.
5. Merge the duplicated RRF code (`answer._merge` and `agent._fuse`) into one helper.

---

## 7.5 Tuning knobs (what you can change and what happens)

| Knob | Where | Default | Effect of increasing | Effect of decreasing |
|---|---|---|---|---|
| `CHUNK_CHARS` | `config.py` | 1200 | Broader chunks, more context per hit, vaguer matches | Sharper matches, more chunks, may lose context |
| `CHUNK_OVERLAP` | `config.py` | 150 | Fewer cut sentences, bigger database | Risk of cut sentences |
| `CONTEXT_K` | `config.py` | 4 | More evidence, slower, can confuse a small model | Faster, may miss a needed source |
| `CONTEXT_CHARS` | `config.py` | 1000 | More of each source is read | Faster, risk of cutting the key sentence |
| `POOL` | `retrieve.py` | 6 | More candidates for merging, a little slower | May miss chunks ranked mid-table by one ranker |
| `RRF_K` | `retrieve.py` | 60 | Ranks matter less, flatter blend | Top ranks dominate |
| `SOURCE_WEIGHT` | `retrieve.py` | statute 1.0 ... synthetic 0.5 | Raise a type to favour it | Lower to demote it |
| BM25 `k1`, `b` | `retrieve.py` | 1.5, 0.75 | `k1` up: repeated words count more; `b` up: stronger length penalty | |
| `temperature` | `llm.py` | 0.1 | More varied wording, less reliable | More repeatable |
| `num_ctx` | `llm.py` | 4096 | Fits bigger prompts, more RAM, slower | Risk of truncated prompts |
| `max_tokens` (`num_predict`) | calls | 380 / 800 / 200+25n | Longer answers, slower | Cut-off answers |
| `NYAY_LLM_MODEL` | env | `qwen2.5:3b` | Bigger model: better, slower | Smaller: faster, weaker |
| `NYAY_EMBED_MODEL` | env | `multilingual-e5-small` | Rebuild database after change | |
| `NYAY_VERIFY` | env | 1 | | `0` skips the fact-check call: faster, less safe |
| `NYAY_AGENT` | env | 1 | | `0` uses the single-pass pipeline |
| `NYAY_REWRITE` | env | 1 | | `0` skips the rewrite in the single-pass pipeline |
| `NYAY_CACHE` | env | 1 | | `0` turns off the chip cache |
| `NYAY_LLM_THREADS` | env | 0 (auto) | Measured: no gain on our laptop | |

---

# Part 8. Questions you may be asked, with answers

## About the idea

**1. Why not just ask ChatGPT or another cloud model?**
Victims type sensitive money and identity details; keeping them on the local machine avoids sending them to a third party. A plain model also answers from memory and can invent section numbers; ours answers only from verified documents and shows the source. Cost is zero per question.

**2. Why RAG and not training or fine-tuning a model?**
Training from scratch needs billions of words and GPUs; our data is tiny. Fine-tuning blurs facts and makes it hard to show a source or update when a law changes. With RAG, updating knowledge means adding a document and running ingest. Nothing is retrained.

**3. What exactly is RAG?**
Retrieval-Augmented Generation: Retrieve the relevant passages from our documents, Augment the prompt with them, Generate the answer from them. The model is the writer; the documents are the facts.

**4. Does the model learn from users' questions?**
No. The model's weights never change. Each question is independent (the chat history is sent with each request).

## About the data

**5. Where does the data come from, and how do you know it is reliable?**
From official sources: RBI circulars and directions, the NCRP SOP, statutes (BNS sections, IT Act), court judgments, and a few reference papers. Each is in `manifest.py` with a tier. Mislabelled files and duplicates are excluded with a written reason, and invented demo cases are tier 3 so they are never cited as real.

**6. What is a tier?**
The authority ladder. Tier 1 core documents and tier 2 supporting documents are searched by default; tier 3 bulk background is only a fallback; tier 0 is excluded.

**7. What if the law changes?**
Add or replace the document in the manifest and run `python -m rag.ingest --only <id>`. The 2024 fraud directions are already marked as superseded by the 2026 ones and sit in tier 3.

## About chunking, embeddings and search

**8. Why 1,200 characters with 150 overlap?**
About 300 tokens: small enough to match precisely and to fit four of them in the 4,096-token window, large enough to keep a legal paragraph together. The overlap protects sentences at the edge. Statutes are split at section boundaries so Section 318 never mixes with 319.

**9. What is an embedding, simply?**
A list of 384 numbers that represents the meaning of a text. Similar meaning gives nearby numbers, so "money taken without consent" is close to "unauthorised transaction".

**10. Why the `query:` and `passage:` prefixes?**
The e5 model was trained with them. Without them accuracy drops. They also tell the model one text is a short question and the other is a long passage.

**11. Why a multilingual model?**
Users write Hindi and Hinglish. `multilingual-e5-small` still places those near the English legal text. (Answers are written in plain English because the 3B model produced poor Hinglish.)

**12. Why not use only vector search?**
It can miss exact legal terms. Keyword search finds "cheating" and "Section 66D" exactly. Hybrid raised hit@5 from 72% to 86% on our test questions.

**13. What is BM25?**
A classic keyword ranking: rare words count more, repeated words saturate, long chunks are slightly discounted. We wrote it in about 30 lines.

**14. What is RRF and why use it?**
Reciprocal Rank Fusion: every ranker gives a chunk `1 / (60 + rank)`; the scores are added. It combines rankings without comparing their different scales. We multiply by a source weight so rules outrank court cases.

**15. What is ChromaDB and why this one?**
A vector database that runs inside Python and stores to a folder. No server, supports metadata filters (tier, category). Perfect for a project this size. FAISS, Qdrant and pgvector are alternatives.

**16. What does the cosine score mean? Is 0.88 good?**
It measures similarity of meaning from 0 to 1. Scores of the best chunks here sit around 0.85 to 0.92, so absolute values mean little; the **ranking** matters. The final order comes from RRF, not from the score.

## About the model and the agent

**17. Which model, and why that one?**
`qwen2.5:3b` through Ollama: about 1.9 GB, runs on an 8 GB CPU laptop, follows instructions and JSON schemas reasonably. A 7B model is better but slower and tight on memory.

**18. What does "local" mean, and does anything go online?**
The model runs in the Ollama process on the same machine (`127.0.0.1`). Questions never leave the laptop. Internet is only needed once, to download models.

**19. Why is it slow?**
No GPU: about 10 to 14 tokens per second, and each question makes three model calls, each reading its prompt first. We keep the model loaded (`keep_alive`), limit sources to four short ones, and pre-compute the demo chips.

**20. What is an "agent" here? Is it autonomous?**
It is a fixed pipeline of small model jobs with a tool (search): understand, search, compose, verify, follow-up. It does not decide to do arbitrary things; the steps are fixed in code. The benefit is that a small model does each short job well.

**21. What is structured output?**
We pass a JSON schema to Ollama and it forces the model's reply to follow it. We always get fields like `answerable` and `source`, so the code can check them.

**22. What stops the model hallucinating?**
Seven layers (Part 7.1): sources only, a strict prompt, low temperature, per-claim source numbers, a section-number check against the cited source, an LLM fact-check that denies by default, and honest fallbacks. Citations come from stored metadata, not from the model.

**23. Can it still be wrong?**
Yes. The section check only proves a number exists in the source, not that it is applied correctly, and the verifier is also a small model. That is why every answer is labelled information, not advice, includes citations to check, and points to a lawyer or DLSA.

**24. What happens if the model is not running?**
`LLMUnavailable` is caught and the user gets the most relevant provisions (`retrieval_only`). The practical guide (steps, contacts, letters) still works because it is rule-based.

**25. Why is the checklist written by you and not by the AI?**
It must be complete, consistent and fast, and the model's extra steps were generic. The AI explains the user's legal position; our guide gives the instructions. It also works offline.

## About engineering

**26. Why no LangChain?**
We wanted every step to be visible and explainable. The whole pipeline is about 1,700 lines of plain Python with `chromadb`, `sentence-transformers` and the standard library.

**27. How does the live progress work?**
`/api/ask/stream` runs the agent in a worker thread and pushes step events into a queue; the response streams them as Server-Sent Events, so the page shows "Searching... Fact-checking..." while the model works.

**28. Who can use it?**
Registered users only; the API returns 401 without a valid sign-in token.

**29. How did you test it?**
Three levels: 34 retrieval questions (hit@k), 10 logic tests with a fake LLM, and 11 answer scenarios with must-contain, must-not-contain, must-cite and must-refuse rules. See Part 7.2.

**30. What would you do next?**
Collect the missing documents (Digital Lending Directions, Ombudsman Scheme, NPCI dispute process, KYC Master Direction), try a larger model or GPU, add a re-ranker, and grow the evaluation set.

---

# Part 9. The PPT: slide-by-slide plan

**Target:** 18 slides, about 15 to 18 minutes plus a 3-minute demo. Keep 3 to 5 short lines per slide; the rest goes in the speaker notes below. Suggested look: one accent colour, a big simple diagram on the slides that carry a flow. A good source for each diagram is already in this document.

| # | Slide title | On the slide | Speaker notes (say this) | Visual |
|---|---|---|---|---|
| 1 | Nyay Mitra: a private legal helper for fraud victims | Name, team, "Local LLM + RAG for banking, UPI and loan fraud" | One sentence: "People who lose money to scams need to know their rights and what to do, quickly and reliably." | Logo + title |
| 2 | The problem | Victims do not know who bears the loss; wrong advice costs money; legal text is hard | "A single day's delay can change how much you lose. And the answer must come with proof." | 3 icons |
| 3 | Why a plain chatbot is not enough | Answers from memory; invents sections; no 2026 rules; sends data to a third party | "A confident wrong section number is worse than no answer." | Table: plain LLM vs ours |
| 4 | Our idea in one line | "The LLM is the writer, the documents are the facts, our code is the safety net." | Explain RAG in three words: Retrieve, Augment, Generate. | Figure 1 from `docs/Nyay_Mitra_LocalLLM_RAG_Explained.pdf` (plain LLM vs RAG) |
| 5 | Key terms | LLM, token, embedding, vector database, chunk, hybrid search, agent | One sentence each from Part 2. Do not read the whole table | Term cards |
| 6 | Architecture | Browser, FastAPI, Agent, ChromaDB, Ollama (local model) | "Everything inside the dashed box runs on this laptop." | Box diagram (Part 1.3) |
| 7 | Building the knowledge base | manifest, extract, clean, chunk, embed, store | "Done once. 36 documents became 1,787 searchable pieces." | Pipeline arrows with numbers |
| 8 | Choosing and controlling the sources | Tiers 1/2/3/0; categories; excluded files with reasons; synthetic never cited | "A legal bot is only as trustworthy as its sources." | Tier ladder |
| 9 | Cleaning and chunking | Remove page numbers and headers; cut by legal section; 1,200 chars, 150 overlap; header line | Show the real Section 318 chunks (Part 4.5). | Before/after text, overlap highlight |
| 10 | Embeddings: meaning as numbers | 384 numbers per chunk; similar meaning = nearby; works for Hindi/Hinglish | Use "money taken without consent" vs "unauthorised transaction" | 2D scatter sketch |
| 11 | Hybrid search | Meaning + keywords, merged by rank (RRF), rules weighted above court cases | "Each finds what the other misses." | Two lists merging into one |
| 12 | Proof that hybrid helps | hit@5 72% to 86% (29 questions) | Mention it is a small test set | Bar chart (2 bars) |
| 13 | The local model | Ollama, `qwen2.5:3b`, 1.9 GB, offline, JSON-schema output | "Private, free, runs on an 8 GB laptop. The price is speed." | Photo/diagram of laptop |
| 14 | The agent: five small steps | Understand, Search, Compose, Verify, Follow-up | "Small models are good at short jobs. So we give them short jobs." | Flowchart with the 3 LLM calls marked |
| 15 | A real example | The OTP question; raw question finds cases, legal query finds the RBI circular | Part 6's table: why the agent writes its own queries | Two-column result list |
| 16 | Seven layers against hallucination | The table from Part 7.1 | Highlight "citations from metadata, not from the model" and "default-deny verifier" | Layer stack |
| 17 | Results and honest limits | 86% hit@5; 7/11 on the answer test (old pipeline); 40 to 75 s; weak 3B summaries; gaps in documents | Use the wording in Part 7.3. Honesty earns trust | Two columns: works / to improve |
| 18 | Next steps and takeaway | Missing documents, larger model/GPU, re-ranker, bigger test set | "Local, private, grounded, checkable." Then: demo | One-line takeaway |

**Backup slides (keep hidden, show if asked):** tuning knobs (Part 7.5), the line-by-line of `retrieve.py` (Part 5.1), the prompt text (`agent_prompts.py`), the model comparison (Part 3.3).

## Design tips
- One idea per slide; no code walls. If you must show code, show 5 to 8 lines: the RRF loop in `retrieve.py` lines 138 to 143 is the best candidate.
- Use the same colours for the same ideas: one colour for "offline/ingest", another for "online/answer", red for safety checks.
- Number your figures and put the real numbers on them (1,787 chunks, 384 dimensions, 86%).

---

# Part 10. Demo script (3 minutes)

**Before you start (checklist):**
1. Start Ollama (`ollama serve`) and check `ollama list` shows `qwen2.5:3b`.
2. Start the backend from `backend/`; wait for `[SUCCESS] RAG knowledge base loaded.` and `[SUCCESS] Local AI model loaded into memory.`
3. Open `GET /api/ask/status`: it should show `knowledge_base: true`, `chunks: 1787`, `llm_running: true`.
4. Start the frontend, sign in (the chat is for registered users only).
5. Read `rag/cached_answers.json` once so you know what the chips will say. If it does not exist, run `python -m rag.cache` first.

**Run of show:**
1. **Chip question (instant):** click the OTP chip. Say: "This one is pre-computed by the same agent so we do not wait."
2. **Live question (the real thing):** type "Someone debited Rs 20,000 from my account without my OTP. I told the bank the same day. Do I lose the money?" While the progress lines appear, narrate: understand, search, compose, verify.
3. **Point at the screen:** the answer, the **citation badges** (RBI circular), the practical steps and contacts, the complaint letters.
4. **Show refusal:** ask "What is the capital of France?" and show the honest "outside banking, UPI and loan fraud" reply.
5. **Show retrieval only (optional):** stop Ollama and ask again to show the provisions-only fallback.

**If something fails:** say "this is the local model loading on a laptop CPU" and switch to the pre-computed chip; keep the status endpoint open as proof the system is up.

---

# Part 11. One-page cheat sheet

## Commands (run from `backend/`)
```
python -m rag.extract --tiers 1 2          # PDFs to text
python -m rag.chunk bns_2023 --section 318 # see how a document is chunked
python -m rag.ingest --reset               # build the vector database
python -m rag.ingest --only <doc_id>       # refresh one document
python -m rag.retrieve_test -v --mode both # retrieval quality, vector vs hybrid
python -m rag.agent_eval --agent           # answer facts test with the agent
python -m rag.cache                        # rebuild the chip answers
```

## Flow in one line
`question -> UNDERSTAND (LLM) -> SEARCH (embed + BM25 + RRF) -> COMPOSE (LLM) -> VERIFY (regex + LLM) -> guide.py -> answer + citations`

## Numbers
36 documents | 1,787 chunks | 384 dimensions | 1,200 chars / 150 overlap | 4 sources of 1,000 chars | 4,096-token window | `qwen2.5:3b` 1.9 GB | hit@5 86% (vs 72%) | 3 LLM calls per question | 40 to 75 s on CPU

## Glossary
| Term | One line |
|---|---|
| RAG | Look up documents first, then let the model write from them |
| Chunk | A searchable piece of a document (about 300 tokens) |
| Embedding | Meaning as 384 numbers |
| Cosine similarity | How close two meanings are, 0 to 1 |
| Vector database | Finds the nearest embeddings fast (ChromaDB) |
| BM25 | Keyword ranking: rare words matter more |
| RRF | Merge ranked lists by `1 / (60 + rank)` |
| Tier | Authority level of a source (1 core to 3 background; 0 excluded) |
| Metadata filter | Restrict search by tier or category |
| Temperature | Randomness of the model; low = factual |
| Context window | Max tokens the model can read and write (4,096) |
| Structured output | Model reply forced to follow a JSON schema |
| Grounding | Every claim tied to a source passage |
| Hallucination | Confident but invented content |
| Agent | Several small model jobs plus a tool (search) |
| Quantisation | Storing model weights in fewer bits so it fits a laptop |

## Self-test: can you answer these without looking?
1. Why does each embedding model get its own database folder?
2. What does `1 - dist` convert, and why?
3. In RRF, what is added for a chunk ranked 3rd by one ranker and 1st by another (ignoring the weight)? (`1/63 + 1/61`)
4. Why is the final result order not the same as the cosine score order?
5. Why do we search with both the user's words and the model-written queries?
6. What does the verifier do with a claim it does not explicitly approve?
7. Which parts of the answer are written by the AI and which by our rules?
8. What happens when Ollama is off?
9. Why is `ask()` a plain `def` and not `async def`?
10. Which numbers show that hybrid search helped, and which file produces them?
