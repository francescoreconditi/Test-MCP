"""Attachment model for file storage."""
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from backend.database import Base

if TYPE_CHECKING:
    from backend.models.message import Message


class Attachment(Base):
    """File attachment model."""

    __tablename__ = "attachments"
    __allow_unmapped__ = True

    id = Column(String, primary_key=True, index=True)
    message_id = Column(String, ForeignKey("messages.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String, nullable=False)
    filepath = Column(String, nullable=False)
    content_type = Column(String, nullable=False)
    size = Column(Integer, nullable=False)  # Size in bytes
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    message = relationship("Message", back_populates="attachments")

    def __repr__(self):
        return f"<Attachment(id={self.id}, filename={self.filename}, message_id={self.message_id})>"