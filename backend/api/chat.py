"""Chat API endpoints."""
import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
import structlog

from backend.database import get_db
from backend.api.schemas import ChatRequest, ToolCallApproval
from backend.services.chat_orchestrator import ChatOrchestrator
from backend.repositories.session_repository import SessionRepository
from backend.repositories.message_repository import MessageRepository
from backend.repositories.tool_call_repository import ToolCallRepository
from backend.services.openai_service import OpenAIService
from backend.services.mcp_client import MCPClient
from backend.api.dependencies import get_openai_service, get_mcp_client

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/api/chat", tags=["chat"])


async def _get_orchestrator(
    db: AsyncSession,
    openai_service: OpenAIService,
    mcp_client: MCPClient,
) -> ChatOrchestrator:
    """Helper to create chat orchestrator."""
    return ChatOrchestrator(
        openai_service=openai_service,
        mcp_client=mcp_client,
        message_repo=MessageRepository(db),
        tool_call_repo=ToolCallRepository(db),
    )


@router.post("/stream")
async def stream_chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    openai_service: OpenAIService = Depends(get_openai_service),
    mcp_client: MCPClient = Depends(get_mcp_client),
):
    """
    Stream chat responses with SSE.

    This endpoint provides Server-Sent Events (SSE) for real-time chat streaming.
    """
    orchestrator = await _get_orchestrator(db, openai_service, mcp_client)

    # Verify session exists
    session_repo = SessionRepository(db)
    session = await session_repo.get_by_id(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    async def event_generator():
        """Generate SSE events."""
        try:
            async for event in orchestrator.stream_chat(
                session_id=request.session_id,
                user_message=request.message,
                use_mcp=request.use_mcp,
                enabled_servers=request.enabled_servers,
            ):
                # Format as SSE
                event_data = json.dumps(event)
                yield f"data: {event_data}\n\n"

        except Exception as e:
            logger.error("stream_error", error=str(e))
            error_event = json.dumps({"type": "error", "error": str(e)})
            yield f"data: {error_event}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        },
    )


@router.post("/tool/approve")
async def approve_tool_call(
    approval: ToolCallApproval,
    db: AsyncSession = Depends(get_db),
    openai_service: OpenAIService = Depends(get_openai_service),
    mcp_client: MCPClient = Depends(get_mcp_client),
):
    """
    Approve and execute a pending tool call.

    This endpoint is used when tool approval is required.
    """
    orchestrator = await _get_orchestrator(db, openai_service, mcp_client)

    try:
        result = await orchestrator.execute_approved_tool(
            tool_call_id=approval.tool_call_id, approved_by=approval.approved_by
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error("tool_approval_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))