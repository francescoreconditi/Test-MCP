"""Summary generation API endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.api.schemas import SummaryRequest, SummaryResponse
from backend.services.openai_service import OpenAIService
from backend.repositories.session_repository import SessionRepository
from backend.repositories.message_repository import MessageRepository
from backend.api.dependencies import get_openai_service

router = APIRouter(prefix="/api/summary", tags=["summary"])


@router.post("", response_model=SummaryResponse)
async def generate_summary(
    request: SummaryRequest,
    db: AsyncSession = Depends(get_db),
    openai_service: OpenAIService = Depends(get_openai_service),
):
    """
    Generate an HTML summary of conversation messages.

    This creates a clean, semantic HTML summary suitable for display in the UI.
    """
    # Verify session exists
    session_repo = SessionRepository(db)
    session = await session_repo.get_by_id(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Get messages
    message_repo = MessageRepository(db)

    if request.message_ids:
        # Get specific messages
        messages = []
        for msg_id in request.message_ids:
            msg = await message_repo.get_by_id(msg_id)
            if msg and msg.session_id == request.session_id:
                messages.append(msg)
    else:
        # Get all session messages
        messages = await message_repo.get_recent_by_session(request.session_id)

    if not messages:
        raise HTTPException(status_code=400, detail="No messages to summarize")

    # Convert to format for OpenAI
    message_dicts = [{"role": msg.role.value, "content": msg.content} for msg in messages]

    try:
        html = await openai_service.generate_html_summary(message_dicts)
        return SummaryResponse(html=html, message_count=len(messages))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summary generation failed: {str(e)}")