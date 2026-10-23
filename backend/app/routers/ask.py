"""POST /api/ask - the endpoint the Ask Nyaya chat page calls.

Flow: message (+ chat history) -> rag.agent.run_agent() -> {answer, steps, citations, follow_up_question, trace, ...}
(set NYAY_AGENT=0 to fall back to the single-pass rag.answer.answer_question())
The heavy RAG imports (embedding model, ChromaDB) are loaded on first use / at warm-up,
so the rest of the API (login etc.) still starts instantly and works even if RAG is not set up.
"""
from typing import List, Literal, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api", tags=["Ask Nyaya (RAG)"])

MAX_HISTORY_TURNS = 12


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    text: str      # long earlier replies are fine; the agent only reads the first 600 characters of each


class AskRequest(BaseModel):
    # min_length is 1 on purpose: answers to the agent's follow-up questions are often "2" or "no".
    message: str = Field(..., min_length=1, max_length=1500)
    history: List[ChatTurn] = Field(default_factory=list)   # trimmed to the latest turns in ask()
    category: Optional[Literal["banking_fraud", "upi_fraud", "loan_fraud"]] = None


class Citation(BaseModel):
    section: str
    act: str
    description: str


class Helpline(BaseModel):
    number: str
    portal: str
    text: str


class SourceRef(BaseModel):
    n: int
    citation: str
    score: float
    doc_id: str


class TraceStep(BaseModel):
    step: str
    detail: str
    seconds: float


class AskResponse(BaseModel):
    mode: Literal["llm", "no_answer", "retrieval_only"]
    answerable: bool
    answer: str
    steps: List[str]
    citations: List[Citation]
    helpline: Helpline
    disclaimer: str
    query_used: str
    warnings: List[str]
    sources: List[SourceRef]
    follow_up_question: str = ""
    trace: List[TraceStep] = []


@router.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    # Plain `def` on purpose: FastAPI runs it in a worker thread, so the slow
    # CPU-bound model call does not freeze other requests (e.g. login).
    try:
        from rag import config
        from rag.agent import run_agent
        from rag.answer import answer_question
    except ImportError as e:
        raise HTTPException(status_code=503, detail=f"RAG components are not installed: {e}")
    try:
        if config.USE_AGENT:
            history = [t.model_dump() for t in req.history[-MAX_HISTORY_TURNS:]]
            return run_agent(req.message, category=req.category, history=history)
        return answer_question(req.message, category=req.category)
    except Exception as e:  # e.g. vector database not built yet
        raise HTTPException(status_code=503, detail=f"The legal knowledge base is not ready: {e}")


@router.get("/ask/status")
def ask_status():
    """Quick health check for the demo: is the knowledge base built and is the LLM running?"""
    info = {"knowledge_base": False, "chunks": 0, "llm_running": False, "llm_model": None}
    try:
        from rag import config, llm
        from rag.retrieve import _collection
        info["chunks"] = _collection().count()
        info["knowledge_base"] = info["chunks"] > 0
        info["llm_model"] = config.LLM_MODEL
        info["llm_running"] = llm.is_available()
    except Exception as e:
        info["error"] = str(e)[:200]
    return info
