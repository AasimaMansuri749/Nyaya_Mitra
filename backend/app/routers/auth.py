import re
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from ..database import get_db
from ..models import User
from ..schemas import UserRegisterRequest, UserLoginRequest, AuthResponse, UserData, MessageResponse
from ..auth import hash_password, verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

PHONE_COLUMN_LENGTH = 15   # models.User.phone_number is String(15)


def _digits_only(column):
    """SQL expression: the stored phone with spaces, '+', '-' and brackets removed, so any format matches."""
    for ch in (" ", "+", "-", "(", ")", "."):
        column = func.replace(column, ch, "")
    return column


def _find_by_phone(db: Session, clean_phone: str):
    """Find a user by the last 10 digits of a phone number, whatever format it was stored in."""
    if len(clean_phone) < 10:
        return None
    return db.query(User).filter(
        User.phone_number.isnot(None),
        _digits_only(User.phone_number).like(f"%{clean_phone[-10:]}")
    ).first()


def _phone_to_store(raw, clean_phone):
    """Keep the number as typed when it fits the column, otherwise store just the digits."""
    if not clean_phone:
        return None
    raw = raw.strip()
    return raw if len(raw) <= PHONE_COLUMN_LENGTH else clean_phone


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(req: UserRegisterRequest, db: Session = Depends(get_db)):
    """
    Register a new user in MySQL and return a JWT access token.
    """
    normalized_email = req.email.strip().lower()
    clean_phone = re.sub(r"\D", "", req.phone_number or "")

    # Check if email is already registered
    existing_by_email = db.query(User).filter(func.lower(User.email) == normalized_email).first()
    if existing_by_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email is already registered."
        )

    # Check if phone number is already registered (if provided)
    if clean_phone and not 10 <= len(clean_phone) <= 15:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please enter a valid mobile number (10 to 15 digits)."
        )
    if _find_by_phone(db, clean_phone):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this mobile number is already registered."
        )

    # Hash the password with bcrypt
    hashed = hash_password(req.password)

    # Save user to MySQL
    new_user = User(
        full_name=req.full_name.strip(),
        email=normalized_email,
        phone_number=_phone_to_store(req.phone_number, clean_phone),
        password_hash=hashed
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Issue access token
    token = create_access_token(user_id=new_user.user_id)

    return AuthResponse(
        access_token=token,
        token_type="bearer",
        user=UserData(**new_user.to_dict())
    )

@router.post("/login", response_model=AuthResponse)
def login(req: UserLoginRequest, db: Session = Depends(get_db)):
    """
    Sign in an existing user with email or phone number and password.
    """
    trimmed = req.identifier.strip().lower()
    clean_phone = re.sub(r"\D", "", req.identifier)

    # Search user by email or phone
    query = db.query(User).filter(func.lower(User.email) == trimmed)
    user = query.first()

    if not user:
        user = _find_by_phone(db, clean_phone)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No account found with this email or mobile number."
        )

    # Verify password hash
    if not verify_password(req.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password. Please verify and try again."
        )

    # Issue access token
    token = create_access_token(user_id=user.user_id)

    return AuthResponse(
        access_token=token,
        token_type="bearer",
        user=UserData(**user.to_dict())
    )

@router.get("/me", response_model=UserData)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """
    Get profile of the currently authenticated user via JWT Bearer token.
    """
    return UserData(**current_user.to_dict())

@router.post("/logout", response_model=MessageResponse)
def logout():
    """
    Log out the user. The client removes stored JWT tokens.
    """
    return MessageResponse(message="Successfully signed out.")
