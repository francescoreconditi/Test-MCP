"""Tool call repository for database operations."""
import uuid
from typing import List, Optional
from datetime import datetime

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.tool_call import ToolCall


class ToolCallRepository:
    """Repository for tool call operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self, session_id: str, server: str, tool: str, args: str, approved_by: Optional[str] = None
    ) -> ToolCall:
        """Create a new tool call record."""
        tool_call = ToolCall(
            id=str(uuid.uuid4()),
            session_id=session_id,
            server=server,
            tool=tool,
            args=args,
            approved_by=approved_by,
            approved=approved_by is not None,
        )
        self.db.add(tool_call)
        await self.db.flush()
        return tool_call

    async def get_by_id(self, tool_call_id: str) -> Optional[ToolCall]:
        """Get tool call by ID."""
        result = await self.db.execute(select(ToolCall).where(ToolCall.id == tool_call_id))
        return result.scalar_one_or_none()

    async def get_by_session(self, session_id: str, limit: int = 100, offset: int = 0) -> List[ToolCall]:
        """Get tool calls by session ID."""
        result = await self.db.execute(
            select(ToolCall)
            .where(ToolCall.session_id == session_id)
            .order_by(desc(ToolCall.created_at))
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def update_execution(
        self, tool_call_id: str, output: Optional[str] = None, error: Optional[str] = None
    ) -> Optional[ToolCall]:
        """Update tool call execution result."""
        tool_call = await self.get_by_id(tool_call_id)
        if tool_call:
            tool_call.executed_at = datetime.utcnow()
            tool_call.output = output
            tool_call.error = error
            await self.db.flush()
        return tool_call

    async def approve(self, tool_call_id: str, approved_by: str) -> Optional[ToolCall]:
        """Approve a tool call."""
        tool_call = await self.get_by_id(tool_call_id)
        if tool_call:
            tool_call.approved = True
            tool_call.approved_by = approved_by
            await self.db.flush()
        return tool_call

    async def get_pending_approvals(self, session_id: str) -> List[ToolCall]:
        """Get pending tool calls awaiting approval."""
        result = await self.db.execute(
            select(ToolCall)
            .where(ToolCall.session_id == session_id, ToolCall.approved == False)  # noqa: E712
            .order_by(ToolCall.created_at)
        )
        return list(result.scalars().all())