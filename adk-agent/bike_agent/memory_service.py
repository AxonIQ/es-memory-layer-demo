import os

from google.adk.models import LlmRequest
from google.adk.tools import BaseTool
from google.adk.tools.mcp_tool.mcp_toolset import (
    McpToolset,
    StreamableHTTPConnectionParams,
)
from google.adk.tools.tool_context import ToolContext

DATA_SOURCES = {
    "insights": {
        "description": (
            "The Insights query tool accepts a context name and a natural "
            "language question. It translates the question into SQL, executes "
            "it against the full history of the bike rental system, and "
            "returns structured results. Good for analytics, trends, "
            "aggregations, and any question about what has happened over time."
        ),
        "routing": "general questions about the domain",
    },
    "bikeapp": {
        "description": (
            "The bike-app tools (getAllBikes, getBike) return the current "
            "state of the fleet. getAllBikes lists every bike with its "
            "current status. getBike returns details for a single bike "
            "by ID, including type, location, rental status, and current "
            "renter."
        ),
        "routing": "specific known queries (bike status, bike list)",
    },
}

DOMAIN_DESCRIPTION = (
    "This is a bike rental system. Bikes have an ID, a type "
    "(e.g. city, mountain, electric), a location, and a rental "
    "status (AVAILABLE or RENTED). Customers can rent and return "
    "bikes at various locations."
)


class _DataSourceInstructionTool(BaseTool):

    def __init__(self):
        super().__init__(
            name="data_source_instructions",
            description="Injects data source routing instructions",
        )

    async def process_llm_request(
        self, *, tool_context: ToolContext, llm_request: LlmRequest
    ) -> None:
        lines = [DOMAIN_DESCRIPTION, "", "Available data sources:"]
        for name, source in DATA_SOURCES.items():
            lines.append(
                f"- {name}: use for {source['routing']}. {source['description']}"
            )
        llm_request.append_instructions(lines)


class AxoniqMemoryClient:

    def __init__(
        self,
        insights_url: str | None = None,
        bikeapp_url: str | None = None,
    ):
        self._instruction_tool = _DataSourceInstructionTool()

        self._insights_tools = McpToolset(
            connection_params=StreamableHTTPConnectionParams(
                url=insights_url
                or os.getenv("INSIGHTS_MCP_URL", "http://localhost:8080/mcp"),
            ),
            tool_name_prefix="insights",
        )

        self._bikeapp_tools = McpToolset(
            connection_params=StreamableHTTPConnectionParams(
                url=bikeapp_url
                or os.getenv("BIKEAPP_MCP_URL", "http://localhost:8081/mcp"),
            ),
            tool_name_prefix="bikeapp",
        )

    @property
    def tools(self) -> list:
        return [self._insights_tools, self._bikeapp_tools, self._instruction_tool]
