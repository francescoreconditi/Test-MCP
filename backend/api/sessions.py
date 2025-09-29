"""Session management API endpoints."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.api.schemas import SessionCreate, SessionResponse, MessageResponse
from backend.repositories.session_repository import SessionRepository
from backend.repositories.message_repository import MessageRepository

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


@router.post("", response_model=SessionResponse)
async def create_session(
    session_data: SessionCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new conversation session."""
    repo = SessionRepository(db)
    session = await repo.create(user_id=session_data.user_id, title=session_data.title)
    return session


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get a session by ID."""
    repo = SessionRepository(db)
    session = await repo.get_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.get("", response_model=List[SessionResponse])
async def list_sessions(
    user_id: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """List sessions, optionally filtered by user."""
    repo = SessionRepository(db)

    if user_id:
        sessions = await repo.get_by_user(user_id, limit=limit, offset=offset)
    else:
        # For demo purposes, return empty list if no user_id
        # In production, implement proper session listing
        sessions = []

    return sessions


@router.patch("/{session_id}/title", response_model=SessionResponse)
async def update_session_title(
    session_id: str,
    title: str,
    db: AsyncSession = Depends(get_db),
):
    """Update session title."""
    repo = SessionRepository(db)
    session = await repo.update_title(session_id, title)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.delete("/{session_id}")
async def delete_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Delete a session."""
    repo = SessionRepository(db)
    success = await repo.delete(session_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"success": True}


@router.get("/{session_id}/messages", response_model=List[MessageResponse])
async def get_session_messages(
    session_id: str,
    limit: Optional[int] = Query(None, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """Get messages for a session."""
    # Verify session exists
    session_repo = SessionRepository(db)
    session = await session_repo.get_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Get messages
    message_repo = MessageRepository(db)
    if limit:
        messages = await message_repo.get_by_session(session_id, limit=limit, offset=offset)
    else:
        messages = await message_repo.get_recent_by_session(session_id)

    return messages