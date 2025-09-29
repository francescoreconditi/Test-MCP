"""Pydantic schemas for API request/response validation."""
from datetime import datetime
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, Field


# Session Schemas
class SessionCreate(BaseModel):
    """Schema for creating a new session."""

    user_id: Optional[str] = None
    title: str = "New Conversation"


class SessionResponse(BaseModel):
    """Schema for session response."""

    id: str
    user_id: Optional[str]
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int

    class Config:
        from_attributes = True


# Message Schemas
class MessageCreate(BaseModel):
    """Schema for creating a message."""

    content: str
    role: Optional[str] = "user"


class MessageResponse(BaseModel):
    """Schema for message response."""

    id: str
    session_id: str
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True


# Chat Schemas
class ChatRequest(BaseModel):
    """Schema for chat request."""

    session_id: str
    message: str
    use_mcp: bool = False
    enabled_servers: List[str] = Field(default_factory=list)


class ChatStreamEvent(BaseModel):
    """Schema for chat stream events."""

    type: str  # "text_delta", "tool_call_request", "tool_call_result", "done", "error"
    delta: Optional[str] = None
    tool_call_id: Optional[str] = None
    server: Optional[str] = None
    tool: Optional[str] = None
    args: Optional[Dict[str, Any]] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    requires_approval: Optional[bool] = None


# Tool Call Schemas
class ToolCallApproval(BaseModel):
    """Schema for tool call approval."""

    tool_call_id: str
    approved_by: str


class ToolCallResponse(BaseModel):
    """Schema for tool call response."""

    id: str
    session_id: str
    server: str
    tool: str
    args: str
    output: Optional[str]
    approved: bool
    approved_by: Optional[str]
    created_at: datetime
    executed_at: Optional[datetime]
    error: Optional[str]

    class Config:
        from_attributes = True


# MCP Schemas
class MCPServerInfo(BaseModel):
    """Schema for MCP server information."""

    name: str
    type: str
    enabled: bool
    connected: bool


class MCPToolInfo(BaseModel):
    """Schema for MCP tool information."""

    name: str
    server: str
    description: str
    parameters: Dict[str, Any]


# Summary Schemas
class SummaryRequest(BaseModel):
    """Schema for summary generation request."""

    session_id: str
    message_ids: Optional[List[str]] = None  # If None, summarize entire session


class SummaryResponse(BaseModel):
    """Schema for summary response."""

    html: str
    message_count: int