from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.config import CORS_ORIGINS, SEED_DEMO_USER
from app.database import engine, SessionLocal, Base
from app.models import User
from app.auth import hash_password
import threading
from app.routers import auth, ask, lawyers

def _warm_up_rag():
    """Load the embedding model, vector DB and keyword index once. Failure is not fatal."""
    try:
        from rag.retrieve import search
        search("warm up", k=1)
        print("[SUCCESS] RAG knowledge base loaded.")
    except Exception as e:
        print(f"[WARNING] RAG not ready (build it with: python -m rag.ingest): {e}")
        return
    try:
        from rag import llm
        if llm.is_available():
            llm.warm_up()
            print("[SUCCESS] Local AI model loaded into memory.")
        else:
            print("[WARNING] Local AI model not available in Ollama; answers will show provisions only.")
    except Exception as e:
        print(f"[WARNING] Could not pre-load the AI model: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Ensure database connection & seed demo user if table is empty
    print("[INFO] Verifying MySQL connection...")
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("[SUCCESS] MySQL connected successfully.")
        # Create missing tables (no-op for tables that already exist), so a fresh database just works.
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        print(f"[ERROR] MySQL connection error: {e}")

    # Seed the demo user for local demos. Set SEED_DEMO_USER=0 in backend/.env for any real deployment.
    if SEED_DEMO_USER:
        db = None
        try:
            db = SessionLocal()
            demo_user = db.query(User).filter(User.email == "demo@nyayamitra.in").first()
            if not demo_user:
                demo_user = User(
                    full_name="Aakash Sharma",
                    email="demo@nyayamitra.in",
                    phone_number="+91 98765 43210",
                    password_hash=hash_password("Password123")
                )
                db.add(demo_user)
                db.commit()
                print("[INFO] Demo user seeded (demo@nyayamitra.in / Password123).")
        except Exception as e:
            print(f"[WARNING] Could not check or seed demo user: {e}")
        finally:
            if db is not None:
                db.close()

    # Warm up the RAG pipeline in the background so the first chat question is not slow
    threading.Thread(target=_warm_up_rag, daemon=True).start()

    yield

    # Shutdown
    print("[INFO] Shutting down Nyaya Mitra FastAPI backend.")

app = FastAPI(
    title="Nyaya Mitra Authentication API",
    description="FastAPI Backend connected to MySQL for user registration, login, and authentication.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for Vite frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow local development origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Authentication Router
app.include_router(auth.router)

# Include RAG question-answering router
app.include_router(ask.router)
app.include_router(lawyers.router)

@app.get("/")
def root():
    return {
        "status": "online",
        "app": "Nyaya Mitra Auth API",
        "docs": "/docs",
        "endpoints": {
            "register": "POST /api/auth/register",
            "login": "POST /api/auth/login",
            "me": "GET /api/auth/me",
            "logout": "POST /api/auth/logout"
        }
    }

@app.get("/api/health")
def health():
    return {"status": "healthy"}
