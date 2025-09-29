"""Message model for conversation history."""
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
import enum

from backend.database import Base

if TYPE_CHECKING:
    from backend.models.session import Session
    from backend.models.attachment import Attachment


class MessageRole(str, enum.Enum):
    """Message role enumeration."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"


class Message(Base):
    """Conversation message model."""

    __tablename__ = "messages"
    __allow_unmapped__ = True

    id = Column(String, primary_key=True, index=True)
    session_id = Column(String, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(SQLEnum(MessageRole), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    extra_metadata = Column(Text, nullable=True)  # JSON string for additional data

    # Relationships
    session = relationship("Session", back_populates="messages")
    attachments = relationship("Attachment", back_populates="message", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Message(id={self.id}, role={self.role}, session_id={self.session_id})>"