import hashlib
import secrets
from datetime import datetime, timezone

from sqlalchemy import Column, String, Boolean, Integer, ForeignKey, DateTime, Enum as SqlEnum
from sqlalchemy.orm import relationship
import enum

from .base import BaseModel


class TokenScope(str, enum.Enum):
    public = "public"
    admin = "admin"


class ApiToken(BaseModel):
    __tablename__ = "api_tokens"

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user = relationship("User")
    name = Column(String, nullable=False)
    token_hash = Column(String(64), nullable=False, unique=True)
    prefix = Column(String(12), nullable=False)
    scope = Column(SqlEnum(TokenScope), nullable=False, default=TokenScope.public)
    last_used_at = Column(DateTime(timezone=True), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)

    @staticmethod
    def generate_token() -> tuple[str, str, str]:
        raw = "cartiq_" + secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(raw.encode()).hexdigest()
        prefix = raw[:12]
        return raw, token_hash, prefix
