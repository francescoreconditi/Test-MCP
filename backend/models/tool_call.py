"""Tool call model for MCP audit trail."""
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship

from backend.database import Base

if TYPE_CHECKING:
    from backend.models.session import Session


class ToolCall(Base):
    """Tool call audit trail model."""

    __tablename__ = "tool_calls"
    __allow_unmapped__ = True

    id = Column(String, primary_key=True, index=True)
    session_id = Column(String, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    server = Column(String, nullable=False, index=True)  # MCP server name (e.g., "excel", "blender")
    tool = Column(String, nullable=False, index=True)  # Tool name
    args = Column(Text, nullable=False)  # JSON string of arguments
    output = Column(Text, nullable=True)  # JSON string of output
    approved_by = Column(String, nullable=True)  # User ID who approved
    approved = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    executed_at = Column(DateTime, nullable=True)
    error = Column(Text, nullable=True)  # Error message if failed

    # Relationships
    session = relationship("Session", back_populates="tool_calls")

    def __repr__(self):
        return f"<ToolCall(id={self.id}, server={self.server}, tool={self.tool}, approved={self.approved})>"