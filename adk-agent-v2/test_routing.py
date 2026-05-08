import asyncio

from dotenv import load_dotenv
load_dotenv()

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from bike_agent.agent import root_agent

APP_NAME = "bike_rental_test"
USER_ID = "test_user"

QUESTIONS = [
    # Cost policy: both can list bikes, but bikeapp is cheaper
    ("bikeapp", "What bikes are currently available?"),
    # Only insights can answer analytical questions
    ("insights", "How many bikes have been rented in total?"),
    # Freshness policy: "right now" demands realtime -> bikeapp
    ("bikeapp", "Is the first registered bike available right now?"),
    # Insights can answer both parts (most rented + status) in one query
    ("insights", "What is the status of the most rented bike?"),
    # Independent sub-questions: insights for analytics, bikeapp for current list
    ("both", "How many rentals happened today and what bikes are available right now?"),
]


async def main():
    session_service = InMemorySessionService()
    runner = Runner(
        app_name=APP_NAME,
        agent=root_agent,
        session_service=session_service,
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
