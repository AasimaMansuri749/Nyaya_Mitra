from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.config import CORS_ORIGINS
from app.database import engine, SessionLocal, Base
from app.models import User
from app.auth import hash_password
from app.routers import auth

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Ensure database connection & seed demo user if table is empty
    print("[INFO] Verifying MySQL connection...")
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("[SUCCESS] MySQL connected successfully.")
    except Exception as e:
        print(f"[ERROR] MySQL connection error: {e}")

    # Seed demo user if no users exist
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
        db.close()
    except Exception as e:
        print(f"[WARNING] Could not check or seed demo user: {e}")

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
