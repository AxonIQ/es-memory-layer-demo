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
            "language question. It translates the question into SQL and "
            "executes it against the complete event stream of the bike "
            "rental system. Because it has every event, it can answer any "
            "question — analytics, aggregations, trends, and current "
            "state — by deriving the answer from the full history."
        ),
        "freshness": "near-realtime",
        "cost": "medium",
    },
    "bikeapp": {
        "description": (
            "The bike-app tools (getAllBikes, getBike) return the current "
            "state of the fleet. getAllBikes lists every bike with its "
            "current status. getBike returns details for a single bike "
            "by ID, including type, location, rental status, and current "
            "renter. Limited to current-state queries only."
        ),
        "freshness": "realtime",
        "cost": "very low",
    },
}

DOMAIN_DESCRIPTION = (
    "This is a bike rental system. Bikes have an ID, a type "
    "(e.g. city, mountain, electric), a location, and a rental "
    "status (AVAILABLE or RENTED). Customers can rent and return "
    "bikes at various locations."
)

ROUTING_POLICIES = [
    {
        "name": "prefer_single_source",
        "rule": (
            "If a single data source can fully answer the question, "
            "use only that source — do not split across multiple "
            "sources. This reduces latency and avoids coordination "
            "overhead. This takes precedence over freshness: if the "
            "question is primarily analytical and a near-realtime "
            "source can also include the requested state data, use "
            "that single source rather than adding a second call for "
            "realtime freshness. Only fall through to the freshness "
            "policy when the question is purely about current state."
        ),
    },
    {
        "name": "parallel_independent",
        "rule": (
            "If the question contains independent sub-questions that "
            "map to different sources with no data dependency between "
            "them, query those sources in parallel. This policy applies "
            "after prefer_single_source: only fan out when no single "
            "source can fully answer the question."
        ),
    },
    {
        "name": "freshness_override",
        "rule": (
            "Skip this policy when the question involves any analytics, "
            "aggregation, or ranking (e.g. 'most rented', 'total rentals', "
            "'busiest location') — those are fully handled by "
            "prefer_single_source using the analytical source, whose "
            "near-realtime freshness is sufficient for the state portion "
            "of such queries. Apply this policy ONLY when the question "
            "is purely about current state with no analytical component "
            "(e.g. 'is bike X available RIGHT NOW', 'what is bike #7's "
            "current status'). In that case, prefer the source with "
            "freshness=realtime."
        ),
    },
    {
        "name": "cost_tiebreaker",
        "rule": (
            "When multiple sources can answer with equivalent freshness "
            "and completeness, prefer the one with lower cost."
        ),
    },
]


class _DataSourceInstructionTool(BaseTool):

    def __init__(self):
        super().__init__(
            name="data_source_instructions",
            description="Injects data source routing instructions",
        )

    async def process_llm_request(
        self, *, tool_context: ToolContext, llm_request: LlmRequest
    ) -> None:
        lines = [DOMAIN_DESCRIPTION, "", "## Data Sources"]
        for name, src in DATA_SOURCES.items():
            lines.append(f"### {name}")
            lines.append(f"  Freshness: {src['freshness']}")
            lines.append(f"  Cost: {src['cost']}")
            lines.append(f"  {src['description']}")
            lines.append("")

        lines.append("## Routing Policies (apply in priority order)")
        for i, policy in enumerate(ROUTING_POLICIES, 1):
            lines.append(
                f"{i}. **{policy['name']}**: {policy['rule']}"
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
