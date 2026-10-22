from sqlalchemy import Column, BigInteger, String, DateTime, func
from .database import Base

class User(Base):
    __tablename__ = "users"

    user_id = Column(BigInteger, primary_key=True, autoincrement=True, index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    phone_number = Column(String(15), nullable=True, index=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    def to_dict(self):
        return {
            "id": self.user_id,
            "name": self.full_name,
            "email": self.email,
            "phone": self.phone_number or "",
            "role": "Citizen User",
            "createdAt": self.created_at.isoformat() if self.created_at else None,
        }
