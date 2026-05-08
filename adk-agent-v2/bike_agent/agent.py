from google.adk.agents import Agent

from .memory_service import AxoniqMemoryClient

AGENT_INSTRUCTION = """\
You are a bike rental assistant. The available data sources, their
properties (capabilities, freshness, cost), and routing policies are
provided by the AxoniqMemoryClient.

Apply the routing policies in priority order to decide which data
source(s) to query. You may combine multiple data sources in a single
response when useful. Briefly state which routing policy guided your
choice when it is non-obvious.
"""

memory_client = AxoniqMemoryClient()

root_agent = Agent(
    model="anthropic/claude-sonnet-4-6",
    name="bike_rental_agent",
    instruction=AGENT_INSTRUCTION,
    tools=memory_client.tools,
)
