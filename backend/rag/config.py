"""Central settings for the RAG pipeline. Change paths/sizes here, nowhere else."""
import os
from pathlib import Path

RAG_DIR = Path(__file__).resolve().parent
DATA_DIR = RAG_DIR / "data"                 # generated, git-ignored
EXTRACTED_DIR = DATA_DIR / "extracted"      # one .txt per source document
CURATED_DIR = RAG_DIR / "curated"           # small hand-checked texts (e.g. tables that PDF extraction scrambles)

# Where the raw collected files live (override with env vars on another machine).
CORPUS_DIR = Path(os.getenv("NYAY_CORPUS_DIR", r"D:\project_sem_9\banking_corpus"))
TEXT_DIR = Path(os.getenv("NYAY_TEXT_DIR", r"D:\project_sem_9\text_extrected_data"))

# Embedding model: small, multilingual (handles Hindi/Hinglish), runs on CPU.
# e5 models need "query: " / "passage: " prefixes - see embedder.py.
EMBED_MODEL = os.getenv("NYAY_EMBED_MODEL", "intfloat/multilingual-e5-small")

# Vectors from different models are not comparable, so each model gets its own database.
CHROMA_DIR = DATA_DIR / ("chroma_" + EMBED_MODEL.split("/")[-1])

COLLECTION = "nyay_legal"

# Quiet the libraries, and skip the network when the model is already downloaded
# (large downloads are unreliable on some networks).
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("TQDM_DISABLE", "1")
_model_cache = Path.home() / ".cache" / "huggingface" / "hub" / ("models--" + EMBED_MODEL.replace("/", "--"))
if list(_model_cache.glob("snapshots/*/model.safetensors")) or list(_model_cache.glob("snapshots/*/pytorch_model.bin")):
    os.environ.setdefault("HF_HUB_OFFLINE", "1")

# Chunking (characters, roughly 4 chars = 1 token)
CHUNK_CHARS = 1200
CHUNK_OVERLAP = 150
MIN_CHUNK_CHARS = 150    # drop tiny fragments (page numbers, stray headings)

# Retrieval
TOP_K = 5

# Local LLM (Ollama). Install from ollama.com, then: ollama pull qwen2.5:3b
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
LLM_MODEL = os.getenv("NYAY_LLM_MODEL", "qwen2.5:3b")
LLM_TIMEOUT = int(os.getenv("NYAY_LLM_TIMEOUT", "240"))     # seconds; CPU-only laptops are slow
LLM_KEEP_ALIVE = "30m"                                      # keep the model in RAM between questions
# CPU threads for the model; 0 = let Ollama choose. Measured on the dev laptop (i5-1135G7): 4 threads, 8 threads
# and the default all gave 12-14 tokens/s, and changing the value makes Ollama reload the model, so it is opt-in.
LLM_THREADS = int(os.getenv("NYAY_LLM_THREADS", "0"))

# Answering
CONTEXT_K = 4              # sources given to the LLM (more = slower, CPU has to read all of them)
CONTEXT_CHARS = 1000       # max characters taken from each source
# The agent searches 2-4 queries (one per part of the question), so it gets one more source to cover every part.
AGENT_CONTEXT_K = int(os.getenv("NYAY_AGENT_CONTEXT_K", "5"))
REWRITE_QUERY = os.getenv("NYAY_REWRITE", "1") == "1"   # LLM rewrites lay wording into legal terms before search
AGENT_VERIFY = os.getenv("NYAY_VERIFY", "1") == "1"     # agent fact-checks each claim against its source (slower, safer)
USE_CACHE = os.getenv("NYAY_CACHE", "1") == "1"       # serve stored answers for the suggestion chips (see rag/cache.py)
USE_AGENT =os.getenv("NYAY_AGENT", "1") == "1"       # /api/ask uses the multi-step agent (0 = old single-pass pipeline)
