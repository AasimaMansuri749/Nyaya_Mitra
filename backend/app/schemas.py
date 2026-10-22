from typing import Optional
from pydantic import BaseModel, EmailStr, Field

class UserRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone_number: Optional[str] = Field(None, max_length=20)
    password: str = Field(..., min_length=6, max_length=128)

class UserLoginRequest(BaseModel):
    identifier: str = Field(..., description="Email address or phone number")
    password: str = Field(..., min_length=1)

class UserData(BaseModel):
    id: int
    name: str
    email: str
    phone: Optional[str] = ""
    role: str = "Citizen User"
    createdAt: Optional[str] = None

class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserData

class MessageResponse(BaseModel):
    message: str
