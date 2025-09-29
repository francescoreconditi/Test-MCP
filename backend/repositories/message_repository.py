"""Message repository for database operations."""
import uuid
from typing import List, Optional

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.message import Message, MessageRole


class MessageRepository:
    """Repository for message operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self, session_id: str, role: MessageRole, content: str, metadata: Optional[str] = None
    ) -> Message:
        """Create a new message."""
        message = Message(id=str(uuid.uuid4()), session_id=session_id, role=role, content=content, metadata=metadata)
        self.db.add(message)
        await self.db.flush()
        return message

    async def get_by_id(self, message_id: str) -> Optional[Message]:
        """Get message by ID."""
        result = await self.db.execute(select(Message).where(Message.id == message_id))
        return result.scalar_one_or_none()

    async def get_by_session(
        self, session_id: str, limit: Optional[int] = None, offset: int = 0
    ) -> List[Message]:
        """Get messages by session ID."""
        query = select(Message).where(Message.session_id == session_id).order_by(Message.created_at)

        if limit:
            query = query.limit(limit).offset(offset)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_recent_by_session(self, session_id: str, limit: int = 50) -> List[Message]:
        """Get recent messages by session ID (ordered by most recent)."""
        result = await self.db.execute(
            select(Message)
            .where(Message.session_id == session_id)
            .order_by(desc(Message.created_at))
            .limit(limit)
        )
        messages = list(result.scalars().all())
        return list(reversed(messages))  # Return in chronological order

    async def delete(self, message_id: str) -> bool:
        """Delete a message."""
        message = await self.get_by_id(message_id)
        if message:
            await self.db.delete(message)
            await self.db.flush()
            return True
        return False