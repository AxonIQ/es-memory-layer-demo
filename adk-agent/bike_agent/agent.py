from google.adk.agents import Agent

from .memory_service import AxoniqMemoryClient

AGENT_INSTRUCTION = """\
You are a bike rental assistant. The available data sources, and how
to route questions to them, are provided by the AxoniqMemoryClient.

You may combine multiple data sources in a single response when useful.
"""

memory_client = AxoniqMemoryClient()

root_agent = Agent(
    model="anthropic/claude-sonnet-4-6",
    name="bike_rental_agent",
    instruction=AGENT_INSTRUCTION,
    tools=memory_client.tools,
)
