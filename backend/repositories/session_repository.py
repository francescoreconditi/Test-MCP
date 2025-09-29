"""Session repository for database operations."""
import uuid
from typing import List, Optional
from datetime import datetime

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.session import Session


class SessionRepository:
    """Repository for session operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, user_id: Optional[str] = None, title: str = "New Conversation") -> Session:
        """Create a new session."""
        session = Session(id=str(uuid.uuid4()), user_id=user_id, title=title)
        self.db.add(session)
        await self.db.flush()
        return session

    async def get_by_id(self, session_id: str) -> Optional[Session]:
        """Get session by ID."""
        result = await self.db.execute(select(Session).where(Session.id == session_id))
        return result.scalar_one_or_none()

    async def get_by_user(self, user_id: str, limit: int = 50, offset: int = 0) -> List[Session]:
        """Get sessions by user ID."""
        result = await self.db.execute(
            select(Session)
            .where(Session.user_id == user_id)
            .order_by(desc(Session.updated_at))
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def update_title(self, session_id: str, title: str) -> Optional[Session]:
        """Update session title."""
        session = await self.get_by_id(session_id)
        if session:
            session.title = title
            session.updated_at = datetime.utcnow()
            await self.db.flush()
        return session

    async def increment_message_count(self, session_id: str) -> None:
        """Increment message count for a session."""
        session = await self.get_by_id(session_id)
        if session:
            session.message_count += 1
            session.updated_at = datetime.utcnow()
            await self.db.flush()

    async def delete(self, session_id: str) -> bool:
        """Delete a session."""
        session = await self.get_by_id(session_id)
        if session:
            await self.db.delete(session)
            await self.db.flush()
            return True
        return False