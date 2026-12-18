# NyayMitra RAG - progress tracker

Scope: **banking fraud, UPI fraud, loan fraud** (India). Local model + RAG, no training.

## Pipeline (what each file does)

```
manifest.py  ->  extract.py  ->  clean.py  ->  chunk.py  ->  embedder.py + ingest.py  ->  [ChromaDB]
 (which files)   (PDF->text)    (remove noise) (split+tag)   (text -> vectors, store)         |
                                                                                             v
user question -> retrieve.py: vector search + keyword (BM25) search -> merge (RRF) -> authority weights
              -> top-k chunks + citations -> [next: prompt + local LLM (Ollama)] -> answer
```

## Status

| # | Step | File(s) | Status |
|---|------|---------|--------|
| 1 | Folder, settings, document manifest (tiers, categories) | `config.py`, `manifest.py` | done |
| 2 | PDF -> text extraction | `extract.py` | done (38 docs) |
| 3 | Cleaning + chunking with metadata | `clean.py`, `chunk.py` | done (1,105 chunks in tiers 1+2) |
| 4 | Embed + store in ChromaDB | `embedder.py`, `ingest.py` | done (multilingual-e5-small, ~2.5 min) |
| 5 | Hybrid retrieval + 34 test questions | `retrieve.py`, `retrieve_test.py` | done - **hit@5 = 86%** on 29 covered questions |
| 6a | Install Ollama + pull model `qwen2.5:3b` | (system install) | done (DNS fix: run server with `GODEBUG=netdns=cgo`) |
| 6b | Prompts (strict "answer only from sources") + query rewrite | `prompts.py`, `llm.py` | done |
| 6c | Answer pipeline + safety checks (no invented sections, honest "can't answer", offline fallback) | `answer.py`, `test_answer.py` | done - 10/10 tests with a fake LLM |
| 6d | `POST /api/ask`, `GET /api/ask/status`, startup warm-up | `app/routers/ask.py`, `main.py` | done |
| 6e | AskNyaya chat page calls the real API | `src/services/askService.js`, `src/pages/AskNyaya.jsx` | done (build passes) |
| 6f | Test with the REAL model, measure speed, tune prompt | `demo_check.py` | done - see findings below; quality decision pending |
| 7 | Fill data gaps (below) and re-run `python -m rag.ingest --reset` | `manifest.py` | to do |

## How a chat question flows now

```
AskNyaya page -> askService.js -> POST /api/ask -> answer.py
   1. rewrite.. (LLM) lay words -> legal search terms          prompts.REWRITE_SYSTEM
   2. retrieve.py: hybrid search -> 4 best chunks
   3. prompts.py: numbered SOURCES + strict rules -> LLM (Ollama, JSON answer)
   4. safety: drop sentences citing section numbers not in the sources; "answerable:false" -> honest refusal
   5. citations built from chunk metadata (not written by the LLM) -> chat bubble + citation badges
If Ollama is down: returns the relevant provisions only (mode "retrieval_only"), never a crash.
```

## Retrieval results (34 questions, k=5, multilingual-e5-small)

| Method | hit@3 | hit@5 | banking | UPI | loan |
|---|---|---|---|---|---|
| Vector only (meaning) | 66% | 72% | 15/21 | 3/3 | 3/5 |
| **Hybrid (meaning + keywords) + authority weights** | 72% | **86%** | 18/21 | 3/3 | 4/5 |

Run: `python -m rag.retrieve_test --mode both`. Small test set (29 covered questions) - treat as indicative.

What moved the number: BM25 keyword search (exact legal terms like "cheating" -> BNS 318); dropping chapter-heading
junk chunks; moving the NCERT slide deck and the synthetic cases out of default search (tier 3);
authority weighting (statute/regulation/procedure > case law > research/textbook).

### Remaining misses and why
- "money debited without my OTP, who is liable?" (also in Hinglish) and "bank marks my account fraud without hearing":
  **vocabulary gap** - user says "without OTP"/"hearing", documents say "unauthorised electronic banking transaction"/
  "natural justice". Fix: have the LLM rewrite the question into legal terms before searching (step 6).
- "loan in my name using Aadhaar and PAN": no document in the corpus covers identity theft for loans -> collect data.
- 3 "gap" questions (NPCI dispute process, loan processing-fee scam, RBI digital lending): documents not collected.

## Known data issues (decided)

- `RBI_KYC_Master_Direction_Current.pdf` is actually the Credit/Debit Card Directions -> excluded; need the real KYC MD.
- `CFCFRMS_Money_Restoration_Mule_Accounts_2026.pdf` is the PIB release -> excluded (we use the .txt).
- `Investigation_Cyber_Frauds_...pdf` is scanned -> excluded until OCR (needs Tesseract).
- Duplicates (3 IT Act copies, KYC_HUB / LinkedIn PDFs, 2nd Jan Vishwas) -> excluded. See `manifest.py` notes.
- **Documents to collect**: RBI Digital Lending Directions, RBI Ombudsman Scheme 2021, NPCI UPI dispute/chargeback
  procedure, something on identity theft for loans (CIBIL / KYC misuse), the real RBI KYC Master Direction.

## Environment notes
- Large downloads (pip, Hugging Face) stall on this network. The embedding model finished after retries
  (`rag/data/dl_model.py` retries with resume) and is now cached; set `HF_HUB_OFFLINE=1` to avoid network calls.
- `all-MiniLM-L6-v2` (English only) also works as a fallback: `NYAY_EMBED_MODEL=sentence-transformers/all-MiniLM-L6-v2`.
  Each model gets its own database folder under `rag/data/`.

## Log
- Steps 1-5 done. Hybrid search lifted hit@5 from 72% to 86%.

## Real-model test (qwen2.5:3b on 8 GB CPU-only laptop) - findings, 23 Oct 2026

Speed: first call ~45 s (model load), then **40-75 s per question** (reads ~1.5k tokens of sources, ~10 tokens/s).

| Check | Result |
|---|---|
| Out-of-scope question ("capital of France") | correctly refused, helpline shown |
| Invented section numbers | none reached the user (filter + tests) |
| IT Act 66D punishment question | correct and grounded |
| RBI circular found for liability questions | yes, after fixing the rewrite step |
| Liability answers (OTP / who pays) | **partly muddled or inverted** - 3B model misreads the circular |
| Loan taken with Aadhaar/PAN | **misapplied a PMLA section** from the SOP text (passes filter because the number is in the source) |
| Hinglish replies | gibberish when asked to reply in Hinglish -> now forced to plain English |

Bugs found and fixed: rewrite prompt leaked example words ("Aadhaar") into searches; rewrite replaced the user's own words
(now both the original and the rewrite are searched and merged).

Conclusion: **retrieval + citations + safety are solid; the 3B model's written summary is the weak link.**
Options: show verbatim source excerpts under each citation and label the summary "AI summary - verify with the source";
try a 7B model (needs ~5 GB RAM, ~2x slower); or add curated, human-written answer cards for the top scenarios.
