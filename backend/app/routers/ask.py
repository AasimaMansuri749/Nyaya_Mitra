"""POST /api/ask - the endpoint the Ask Nyaya chat page calls.

Flow: message (+ chat history) -> rag.agent.run_agent() -> {answer, steps, citations, follow_up_question, trace, ...}
(set NYAY_AGENT=0 to fall back to the single-pass rag.answer.answer_question())
The heavy RAG imports (embedding model, ChromaDB) are loaded on first use / at warm-up,
so the rest of the API (login etc.) still starts instantly and works even if RAG is not set up.
"""
import json
import queue
import threading
from typing import List, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from ..auth import get_current_user
from ..models import User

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


class GuideContact(BaseModel):
    name: str
    how: str
    when: str


class GuideTemplate(BaseModel):
    title: str
    text: str


class Guide(BaseModel):
    """Practical help written by us (rag/guide.py): steps, contacts, documents and ready-to-send letters."""
    category: str
    scenario: str = ""
    title: str
    explanation: str
    steps: List[str]
    contacts: List[GuideContact]
    documents: List[str]
    documents_tip: str
    key_info: List[str]
    templates: List[GuideTemplate]


class PageLink(BaseModel):
    """A page of this website the reply points to (the chat shows it as a button)."""
    label: str
    to: str


class AskResponse(BaseModel):
    mode: Literal["llm", "no_answer", "retrieval_only", "app_info", "guide_only"]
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
    guide: Optional[Guide] = None
    suggestions: List[str] = []      # questions the user can click to ask next
    links: List[PageLink] = []       # pages of this website that help with the reply


def _answer(req: AskRequest, on_event=None):
    """Shared by /ask and /ask/stream: a question about the app itself is answered directly; otherwise a cached chip
    answer, else the agent (or the single-pass pipeline). Every fraud-related answer then gets the practical guide
    (steps, contacts, documents, letters)."""
    # Questions about the chatbot / website ("which topics do you cover?", "how does this work?", "hello") never need
    # the legal documents or the AI model, so they are answered first, instantly, and even when RAG is not set up.
    from rag import app_info
    intent = app_info.detect_app_intent(req.message)
    if intent:
        if on_event:
            on_event("understand", "Looking that up about Nyaya Mitra")
        return app_info.app_reply(intent)
    try:
        from rag import cache, config
        from rag.agent import run_agent
        from rag.answer import answer_question
        from rag.guide import build_guide
    except ImportError as e:
        raise HTTPException(status_code=503, detail=f"RAG components are not installed: {e}")
    stored = cache.get(req.message, req.category, req.history)
    try:
        if stored:
            result = dict(stored)
        elif config.USE_AGENT:
            history = [t.model_dump() for t in req.history[-MAX_HISTORY_TURNS:]]
            result = run_agent(req.message, category=req.category, history=history, on_event=on_event)
        else:
            result = answer_question(req.message, category=req.category)
    except Exception as e:  # e.g. vector database not built yet
        raise HTTPException(status_code=503, detail=f"The legal knowledge base is not ready: {e}")
    # The guide sees the WHOLE case: every user message (facts are spread over the turns) and the case facts rebuilt
    # from them (rag/case_state.py), so its letters and notes match what the user confirmed, not just the first message.
    from rag.case_state import extract_facts, merge_facts
    from rag.guide import detect_scenario, guide_for_turn
    user_turns = [t.text for t in req.history[-MAX_HISTORY_TURNS:] if t.role == "user"] + [req.message]
    convo = " ".join(user_turns)
    facts = result.get("facts") or merge_facts({}, extract_facts(user_turns), convo)
    full = build_guide(convo, facts, latest=req.message)
    # Show the whole guide only once (first message, or when the kind of fraud changes); a follow-up gets only the part
    # it asks for (letters, steps, contacts or documents), otherwise just the answer.
    earlier = user_turns[:-1]
    before = merge_facts({}, extract_facts(earlier), " ".join(earlier))
    changed = bool(earlier) and detect_scenario(" ".join(earlier), before) != detect_scenario(convo, facts)
    guide = guide_for_turn(full, req.message, first_turn=not earlier, scenario_changed=changed)
    result["guide"] = guide
    # Steps come from the guide (the model's were generic repeats); a follow-up that did not ask for steps gets none.
    result["steps"] = guide["steps"] if guide else []
    return result


@router.post("/ask", response_model=AskResponse)
def ask(req: AskRequest, _user: User = Depends(get_current_user)):
    # Registered users only: get_current_user answers 401 without a valid sign-in token.
    # Plain `def` on purpose: FastAPI runs it in a worker thread, so the slow
    # CPU-bound model call does not freeze other requests (e.g. login).
    return _answer(req)


def _sse(event, data):
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post("/ask/stream")
def ask_stream(req: AskRequest, _user: User = Depends(get_current_user)):
    """Same answer as /ask (registered users only), sent as Server-Sent Events so the page can show progress while the model works:
        event: step    data: {"step": "search", "detail": "..."}      (zero or more)
        event: result  data: <the AskResponse JSON>                    (or)  event: error  data: {"detail": "..."}
    """
    events = queue.Queue()

    def work():
        try:
            result = _answer(req, on_event=lambda step, detail: events.put(("step", {"step": step, "detail": detail})))
            events.put(("result", AskResponse.model_validate(result).model_dump()))
        except HTTPException as e:
            events.put(("error", {"detail": e.detail}))
        except Exception as e:
            events.put(("error", {"detail": f"Something went wrong while looking up your question: {e}"}))
        events.put(None)

    threading.Thread(target=work, daemon=True).start()

    def stream():
        while (item := events.get()) is not None:
            yield _sse(*item)

    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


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
