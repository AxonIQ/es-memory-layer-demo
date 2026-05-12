import asyncio

from dotenv import load_dotenv
load_dotenv()

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from bike_agent.agent import root_agent

# -- Uncomment if InsightsMemoryService is enabled in agent.py --
# from bike_agent.agent import insights_memory

APP_NAME = "bike_rental_test"
USER_ID = "test_user"

QUESTIONS = [
    ("bikeapp", "What bikes are currently available?"),
    ("insights", "How many bikes have been rented in total?"),
]


async def main():
    session_service = InMemorySessionService()
    runner = Runner(
        app_name=APP_NAME,
        agent=root_agent,
        session_service=session_service,
        # -- Uncomment if InsightsMemoryService is enabled --
        # memory_service=insights_memory,
    )

    for expected_source, question in QUESTIONS:
        session = await session_service.create_session(
            app_name=APP_NAME, user_id=USER_ID
        )

        print(f"\n{'='*60}")
        print(f"Q: {question}")
        print(f"Expected routing: {expected_source}")
        print("-" * 60)

        user_content = types.Content(
            parts=[types.Part(text=question)], role="user"
        )

        tool_calls = []
        final_text = []

        async for event in runner.run_async(
            session_id=session.id, user_id=USER_ID, new_message=user_content
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.function_call:
                        tool_calls.append(part.function_call.name)
                    if part.text and event.author == root_agent.name:
                        final_text.append(part.text)

        print(f"Tools called: {tool_calls}")
        print(f"Response: {''.join(final_text)[:200]}...")
        print()


if __name__ == "__main__":
    asyncio.run(main())
