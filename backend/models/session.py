"""Session model for conversation management."""
from datetime import datetime
from typing import List, TYPE_CHECKING

from sqlalchemy import Column, String, DateTime, Integer
from sqlalchemy.orm import relationship

from backend.database import Base

if TYPE_CHECKING:
    from backend.models.message import Message
    from backend.models.tool_call import ToolCall


class Session(Base):
    """Conversation session model."""

    __tablename__ = "sessions"
    __allow_unmapped__ = True

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, nullable=True, index=True)
    title = Column(String, nullable=False, default="New Conversation")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    message_count = Column(Integer, default=0, nullable=False)

    # Relationships
    messages = relationship("Message", back_populates="session", cascade="all, delete-orphan")
    tool_calls = relationship("ToolCall", back_populates="session", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Session(id={self.id}, title={self.title}, created_at={self.created_at})>"