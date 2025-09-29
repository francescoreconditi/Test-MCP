"""FastAPI dependencies."""
from typing import AsyncGenerator
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.services.openai_service import OpenAIService
from backend.services.mcp_client import MCPClient
from backend.repositories.session_repository import SessionRepository
from backend.repositories.message_repository import MessageRepository
from backend.repositories.tool_call_repository import ToolCallRepository
from backend.services.chat_orchestrator import ChatOrchestrator


# Singleton instances
_openai_service: OpenAIService | None = None
_mcp_client: MCPClient | None = None


def get_openai_service() -> OpenAIService:
    """Get OpenAI service instance."""
    global _openai_service
    if _openai_service is None:
        _openai_service = OpenAIService()
    return _openai_service


async def get_mcp_client() -> MCPClient:
    """Get MCP client instance."""
    global _mcp_client
    if _mcp_client is None:
        _mcp_client = MCPClient()
        await _mcp_client.initialize()
    return _mcp_client