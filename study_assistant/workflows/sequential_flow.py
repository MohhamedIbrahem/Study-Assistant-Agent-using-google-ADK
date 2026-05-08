"""
Sequential Workflow – Assembly-Line Study Pipeline.

Executes agents one after another in a fixed order:

    Research ➜ Summary ➜ Quiz ➜ Flashcards ➜ Mind Map

Each agent's output is stored in shared session state via its `output_key`,
and later agents reference that state in their instructions using the
`{state_key}` template syntax.  This guarantees that every downstream agent
has the full context produced by its predecessors.

Typical use-case:
    When you want a *complete, coherent* study package where each piece
    builds on the previous one (e.g. the summary informs the quiz).
"""

from __future__ import annotations

import asyncio
from typing import Optional

from google.adk.agents import SequentialAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from study_assistant.agents.research_agent import create_research_agent
from study_assistant.agents.summary_agent import create_summary_agent
from study_assistant.agents.quiz_agent import create_quiz_agent
from study_assistant.agents.flashcard_agent import create_flashcard_agent
from study_assistant.agents.mindmap_agent import create_mindmap_agent

# ---------------------------------------------------------------------------
# Workflow agent — each sub-agent is a fresh instance (ADK enforces
# single-parent ownership, so we never share instances across pipelines).
# ---------------------------------------------------------------------------

sequential_study_agent = SequentialAgent(
    name="sequential_study_pipeline",
    sub_agents=[
        create_research_agent(),
        create_summary_agent(),
        create_quiz_agent(),
        create_flashcard_agent(),
        create_mindmap_agent(),
    ],
    description=(
        "Runs all five study agents sequentially: "
        "Research → Summary → Quiz → Flashcards → Mind Map."
    ),
)

# ---------------------------------------------------------------------------
# Runner helper
# ---------------------------------------------------------------------------

APP_NAME = "study_assistant_sequential"


async def run_sequential_workflow(
    topic: str,
    user_id: str = "student_1",
    session_id: Optional[str] = None,
) -> dict[str, str]:
    """Execute the sequential study workflow for *topic*.

    Parameters
    ----------
    topic : str
        The subject to study (e.g. ``"Quantum Computing"``).
    user_id : str, optional
        Identifier for the user session.
    session_id : str | None, optional
        Reuse an existing session.  If ``None`` a new one is created.

    Returns
    -------
    dict[str, str]
        Mapping of output keys to their generated content::

            {
                "research_findings": "...",
                "summary": "...",
                "quiz": "...",
                "flashcards": "...",
                "mindmap": "...",
            }
    """
    session_service = InMemorySessionService()
    runner = Runner(
        agent=sequential_study_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )

    session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=user_id,
    )

    user_message = types.Content(
        role="user",
        parts=[types.Part(text=f"Study this topic thoroughly: {topic}")],
    )

    print("\n" + "=" * 70)
    print("🔄  SEQUENTIAL WORKFLOW — Processing agents one by one …")
    print("=" * 70)

    current_agent = ""

    async for event in runner.run_async(
        user_id=user_id,
        session_id=session.id,
        new_message=user_message,
    ):
        # Track which agent is currently producing output
        if hasattr(event, "author") and event.author and event.author != current_agent:
            current_agent = event.author
            print(f"\n▶  Agent: {current_agent}")

        # Capture final textual responses from each agent
        if (
            hasattr(event, "content")
            and event.content
            and event.content.parts
        ):
            for part in event.content.parts:
                if hasattr(part, "text") and part.text:
                    preview = part.text[:120].replace("\n", " ")
                    print(f"   … {preview}{'…' if len(part.text) > 120 else ''}")

    # Read back from session state
    updated_session = await session_service.get_session(
        app_name=APP_NAME,
        user_id=user_id,
        session_id=session.id,
    )

    final_responses: dict[str, str] = {}
    if updated_session and updated_session.state:
        for key in ("research_findings", "summary", "quiz", "flashcards", "mindmap"):
            final_responses[key] = updated_session.state.get(key, "")

    return final_responses


# ---------------------------------------------------------------------------
# Stand-alone execution
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys

    topic = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Machine Learning"
    results = asyncio.run(run_sequential_workflow(topic))

    for section, content in results.items():
        print(f"\n{'=' * 70}")
        print(f"📘  {section.upper().replace('_', ' ')}")
        print("=" * 70)
        print(content[:2000] if content else "(no output)")
