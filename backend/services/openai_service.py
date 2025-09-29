"""OpenAI service for LLM interactions."""
import json
from typing import AsyncGenerator, Dict, List, Optional, Any
import structlog
from openai import AsyncOpenAI

from backend.config import get_settings
from backend.models.message import MessageRole

logger = structlog.get_logger(__name__)
settings = get_settings()


class OpenAIService:
    """Service for interacting with OpenAI API."""

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.default_model = settings.openai_model
        self.reasoning_model = settings.openai_reasoning_model

    def _format_messages(self, messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Format messages for OpenAI API."""
        return [{"role": msg["role"], "content": msg["content"]} for msg in messages]

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Get chat completion from OpenAI.

        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model to use (defaults to settings)
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response

        Returns:
            Assistant's response text
        """
        try:
            response = await self.client.chat.completions.create(
                model=model or self.default_model,
                messages=self._format_messages(messages),
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error("openai_chat_error", error=str(e))
            raise

    async def chat_completion_stream(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> AsyncGenerator[str, None]:
        """
        Stream chat completion from OpenAI.

        Yields:
            Text chunks from the response
        """
        try:
            stream = await self.client.chat.completions.create(
                model=model or self.default_model,
                messages=self._format_messages(messages),
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
            )

            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            logger.error("openai_stream_error", error=str(e))
            raise

    async def chat_with_tools(
        self,
        messages: List[Dict[str, str]],
        tools: List[Dict[str, Any]],
        tool_choice: str = "auto",
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Chat completion with tool calling support.

        Args:
            messages: Conversation messages
            tools: Available tools in OpenAI format
            tool_choice: Tool choice strategy ("auto", "none", or specific tool)
            model: Model to use

        Returns:
            Response dict with message and optional tool_calls
        """
        try:
            response = await self.client.chat.completions.create(
                model=model or self.default_model,
                messages=self._format_messages(messages),
                tools=tools,
                tool_choice=tool_choice,
            )

            message = response.choices[0].message
            result = {"content": message.content, "tool_calls": []}

            if message.tool_calls:
                result["tool_calls"] = [
                    {
                        "id": tc.id,
                        "type": tc.type,
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in message.tool_calls
                ]

            return result

        except Exception as e:
            logger.error("openai_tools_error", error=str(e))
            raise

    async def generate_html_summary(self, messages: List[Dict[str, str]]) -> str:
        """
        Generate HTML summary of conversation.

        Args:
            messages: Conversation messages to summarize

        Returns:
            HTML summary string
        """
        system_prompt = """You are an assistant that produces HTML summaries of conversations.

Create a clean, semantic HTML summary using:
- <h2>/<h3> for headings
- <ul>/<ol> for lists
- <code> for code snippets
- <table> for tabular data
- <p> for paragraphs

Do NOT use:
- Inline CSS styles
- JavaScript
- External resources
- Non-standard HTML tags

Return ONLY the HTML content (no surrounding markdown or explanations)."""

        conversation_text = "\n\n".join([f"{msg['role']}: {msg['content']}" for msg in messages])

        summary_messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Create an HTML summary of this conversation:\n\n{conversation_text}"},
        ]

        try:
            html = await self.chat_completion(summary_messages, temperature=0.3)
            logger.info("html_summary_generated", message_count=len(messages))
            return html
        except Exception as e:
            logger.error("html_summary_error", error=str(e))
            raise

    async def responses_api_stream(
        self, user_message: str, context: Optional[List[Dict[str, str]]] = None, model: Optional[str] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Use OpenAI Responses API for streaming with native tool calling.

        Note: This is a conceptual implementation. The actual Responses API
        may have different interfaces. Adapt based on final OpenAI SDK.

        Args:
            user_message: Current user message
            context: Previous conversation context
            model: Model to use

        Yields:
            Event dicts with type and data
        """
        # Note: OpenAI Responses API is still evolving
        # This implementation uses the standard Chat Completions API
        # Update when Responses API is finalized

        messages = context or []
        messages.append({"role": "user", "content": user_message})

        try:
            async for chunk in self.chat_completion_stream(messages, model=model):
                yield {"type": "text_delta", "delta": chunk}

            yield {"type": "done"}

        except Exception as e:
            logger.error("responses_api_error", error=str(e))
            yield {"type": "error", "error": str(e)}