from __future__ import annotations

import logging
import os

from google.adk.memory.base_memory_service import BaseMemoryService, SearchMemoryResponse
from google.adk.memory.memory_entry import MemoryEntry
from google.adk.sessions.session import Session
from google.adk.tools.mcp_tool.mcp_session_manager import (
    MCPSessionManager,
    StreamableHTTPConnectionParams,
)
from google.genai import types
from mcp.types import TextContent

logger = logging.getLogger(__name__)


class InsightsMemoryService(BaseMemoryService):

    def __init__(
        self,
        insights_url: str | None = None,
        context_name: str = "default",
        tool_name: str = "query",
    ):
        self._context_name = context_name
        self._tool_name = tool_name
        self._session_manager = MCPSessionManager(
            connection_params=StreamableHTTPConnectionParams(
                url=insights_url or os.environ["INSIGHTS_MCP_URL"],
            ),
        )

    async def _resolve_tool_name(self) -> str:
        return self._tool_name

    async def add_session_to_memory(self, session: Session) -> None:
        pass

    async def search_memory(
        self, *, app_name: str, user_id: str, query: str
    ) -> SearchMemoryResponse:
        session = await self._session_manager.create_session()
        tool_name = await self._resolve_tool_name()

        result = await session.call_tool(
            tool_name,
            {"arg0": self._context_name, "arg1": query},
        )

        if result.isError:
            logger.warning("Insights MCP tool returned an error: %s", result.content)
            return SearchMemoryResponse(memories=[])

        entries = [
            MemoryEntry(
                content=types.Content(
                    parts=[types.Part(text=block.text)],
                    role="user",
                ),
                author="insights",
            )
            for block in result.content
            if isinstance(block, TextContent)
        ]
        return SearchMemoryResponse(memories=entries)
