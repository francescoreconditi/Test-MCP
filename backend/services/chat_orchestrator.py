"""Chat orchestrator for coordinating OpenAI and MCP interactions."""
import json
from typing import AsyncGenerator, Dict, List, Optional, Any
import structlog

from backend.services.openai_service import OpenAIService
from backend.services.mcp_client import MCPClient, MCPTool
from backend.repositories.message_repository import MessageRepository
from backend.repositories.tool_call_repository import ToolCallRepository
from backend.models.message import MessageRole
from backend.config import get_settings

logger = structlog.get_logger(__name__)
settings = get_settings()


class ChatOrchestrator:
    """Orchestrator for chat interactions with OpenAI and MCP tools."""

    def __init__(
        self,
        openai_service: OpenAIService,
        mcp_client: MCPClient,
        message_repo: MessageRepository,
        tool_call_repo: ToolCallRepository,
    ):
        self.openai = openai_service
        self.mcp = mcp_client
        self.message_repo = message_repo
        self.tool_call_repo = tool_call_repo

    async def get_conversation_context(self, session_id: str, limit: int = 50) -> List[Dict[str, str]]:
        """Get conversation history for context."""
        messages = await self.message_repo.get_recent_by_session(session_id, limit=limit)
        return [{"role": msg.role.value, "content": msg.content} for msg in messages]

    def _convert_mcp_tools_to_openai_format(self, mcp_tools: List[MCPTool]) -> List[Dict[str, Any]]:
        """Convert MCP tools to OpenAI function calling format."""
        openai_tools = []
        for tool in mcp_tools:
            openai_tools.append(
                {
                    "type": "function",
                    "function": {
                        "name": f"{tool.server}_{tool.name}",
                        "description": f"[{tool.server}] {tool.description}",
                        "parameters": tool.parameters,
                    },
                }
            )
        return openai_tools

    async def stream_chat(
        self,
        session_id: str,
        user_message: str,
        use_mcp: bool = False,
        enabled_servers: Optional[List[str]] = None,
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Stream chat response with optional MCP tool support.

        Args:
            session_id: Session ID
            user_message: User's message
            use_mcp: Enable MCP tool calling
            enabled_servers: List of enabled MCP servers

        Yields:
            Event dicts:
            - {"type": "text_delta", "delta": str}
            - {"type": "tool_call_request", "tool": str, "args": dict, "tool_call_id": str}
            - {"type": "tool_call_result", "tool_call_id": str, "result": dict}
            - {"type": "done"}
            - {"type": "error", "error": str}
        """
        try:
            # Get conversation context
            context = await self.get_conversation_context(session_id, limit=settings.max_conversation_history)

            # Save user message
            await self.message_repo.create(
                session_id=session_id, role=MessageRole.USER, content=user_message
            )

            # Add user message to context
            context.append({"role": "user", "content": user_message})

            # If MCP is disabled, simple streaming
            if not use_mcp or not enabled_servers:
                async for chunk in self.openai.chat_completion_stream(context):
                    yield {"type": "text_delta", "delta": chunk}

                # Save assistant response (accumulated from chunks)
                # Note: In production, accumulate chunks and save at the end
                yield {"type": "done"}
                return

            # MCP-enabled flow with tool calling
            available_tools = []
            for server_name in enabled_servers:
                if await self.mcp.health_check(server_name):
                    tools = await self.mcp.list_tools(server_name)
                    available_tools.extend(tools)

            if not available_tools:
                logger.warning("no_mcp_tools_available", servers=enabled_servers)
                # Fall back to simple streaming
                async for chunk in self.openai.chat_completion_stream(context):
                    yield {"type": "text_delta", "delta": chunk}
                yield {"type": "done"}
                return

            # Convert MCP tools to OpenAI format
            openai_tools = self._convert_mcp_tools_to_openai_format(available_tools)

            # Call OpenAI with tools
            response = await self.openai.chat_with_tools(
                messages=context, tools=openai_tools, tool_choice="auto"
            )

            # Handle tool calls
            if response.get("tool_calls"):
                for tool_call in response["tool_calls"]:
                    function_name = tool_call["function"]["name"]
                    arguments = json.loads(tool_call["function"]["arguments"])

                    # Parse server and tool name
                    parts = function_name.split("_", 1)
                    if len(parts) != 2:
                        logger.error("invalid_tool_name", name=function_name)
                        continue

                    server_name, tool_name = parts

                    # Request approval if required
                    if settings.require_tool_approval:
                        yield {
                            "type": "tool_call_request",
                            "tool_call_id": tool_call["id"],
                            "server": server_name,
                            "tool": tool_name,
                            "args": arguments,
                            "requires_approval": True,
                        }

                        # Create pending tool call record
                        await self.tool_call_repo.create(
                            session_id=session_id,
                            server=server_name,
                            tool=tool_name,
                            args=json.dumps(arguments),
                        )
                        continue

                    # Execute tool (if no approval required or already approved)
                    try:
                        result = await self.mcp.call_tool(server_name, tool_name, arguments)

                        # Log tool call
                        tool_call_record = await self.tool_call_repo.create(
                            session_id=session_id,
                            server=server_name,
                            tool=tool_name,
                            args=json.dumps(arguments),
                            approved_by="system",
                        )

                        await self.tool_call_repo.update_execution(
                            tool_call_id=tool_call_record.id, output=json.dumps(result)
                        )

                        yield {
                            "type": "tool_call_result",
                            "tool_call_id": tool_call["id"],
                            "server": server_name,
                            "tool": tool_name,
                            "result": result,
                        }

                    except Exception as e:
                        logger.error("tool_execution_error", server=server_name, tool=tool_name, error=str(e))
                        yield {
                            "type": "tool_call_error",
                            "tool_call_id": tool_call["id"],
                            "error": str(e),
                        }

            # Stream final response
            if response.get("content"):
                for char in response["content"]:
                    yield {"type": "text_delta", "delta": char}

            yield {"type": "done"}

        except Exception as e:
            logger.error("chat_orchestration_error", error=str(e), session_id=session_id)
            yield {"type": "error", "error": str(e)}

    async def execute_approved_tool(self, tool_call_id: str, approved_by: str) -> Dict[str, Any]:
        """Execute a previously approved tool call."""
        tool_call = await self.tool_call_repo.get_by_id(tool_call_id)
        if not tool_call:
            raise ValueError(f"Tool call {tool_call_id} not found")

        # Approve the tool call
        await self.tool_call_repo.approve(tool_call_id, approved_by)

        # Execute the tool
        try:
            arguments = json.loads(tool_call.args)
            result = await self.mcp.call_tool(tool_call.server, tool_call.tool, arguments)

            # Update execution result
            await self.tool_call_repo.update_execution(tool_call_id=tool_call_id, output=json.dumps(result))

            return {"success": True, "result": result}

        except Exception as e:
            logger.error("approved_tool_execution_error", tool_call_id=tool_call_id, error=str(e))
            await self.tool_call_repo.update_execution(tool_call_id=tool_call_id, error=str(e))
            return {"success": False, "error": str(e)}