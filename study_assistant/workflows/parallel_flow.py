"""
Parallel Workflow – Concurrent Study-Material Generation.

Orchestration pattern:

    1.  Research (sequential – must run first)
    2.  Summary  ╮
        Quiz     │  ← all four run **in parallel**
        Flashcards│
        Mind Map ╯

This is implemented as a **SequentialAgent** whose second sub-agent is a
**ParallelAgent** containing the four downstream agents.

Typical use-case:
    When you want to generate all study materials **as fast as possible**
    and the downstream agents are independent of each other (they all
    read from the same ``research_findings`` state key).

Note on agent instances:
    ADK enforces single-parent ownership — every LlmAgent instance may
    belong to at most one parent SequentialAgent / ParallelAgent.
    We therefore use the `create_*()` factory functions so that the
    parallel and sequential pipelines each own their own distinct objects.
"""

from __future__ import annotations

import asyncio
from typing import Optional

from google.adk.agents import ParallelAgent, SequentialAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from study_assistant.agents.research_agent import create_research_agent
from study_assistant.agents.summary_agent import create_summary_agent
from study_assistant.agents.quiz_agent import create_quiz_agent
from study_assistant.agents.flashcard_agent import create_flashcard_agent
from study_assistant.agents.mindmap_agent import create_mindmap_agent

# ---------------------------------------------------------------------------
# Inner parallel block – runs four agents concurrently
# ---------------------------------------------------------------------------

parallel_generation_agent = ParallelAgent(
    name="parallel_generation",
    sub_agents=[
        create_summary_agent(),
        create_quiz_agent(),
        create_flashcard_agent(),
        create_mindmap_agent(),
    ],
    description=(
        "Runs Summary, Quiz, Flashcard, and Mind-Map agents in parallel, "
        "all reading from state['research_findings']."
    ),
)

# ---------------------------------------------------------------------------
# Outer sequential wrapper – research first, then parallel generation
# ---------------------------------------------------------------------------

parallel_study_agent = SequentialAgent(
    name="parallel_study_pipeline",
    sub_agents=[
        create_research_agent(),        # Step 1: research (must complete first)
        parallel_generation_agent,      # Step 2: generate materials concurrently
    ],
    description=(
        "Research first, then generate Summary + Quiz + Flashcards + "
        "Mind Map in parallel."
    ),
)

# ---------------------------------------------------------------------------
# Runner helper
# ---------------------------------------------------------------------------

APP_NAME = "study_assistant_parallel"


async def run_parallel_workflow(
    topic: str,
    user_id: str = "student_1",
    session_id: Optional[str] = None,
) -> dict[str, str]:
    """Execute the parallel study workflow for *topic*.

    Parameters
    ----------
    topic : str
        The subject to study (e.g. ``"Neural Networks"``).
    user_id : str, optional
        Identifier for the user session.
    session_id : str | None, optional
        Reuse an existing session.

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
        agent=parallel_study_agent,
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
    print("⚡  PARALLEL WORKFLOW — Research first, then generate concurrently …")
    print("=" * 70)

    current_agent = ""

    async for event in runner.run_async(
        user_id=user_id,
        session_id=session.id,
        new_message=user_message,
    ):
        if hasattr(event, "author") and event.author and event.author != current_agent:
            current_agent = event.author
            print(f"\n▶  Agent: {current_agent}")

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
    results = asyncio.run(run_parallel_workflow(topic))

    for section, content in results.items():
        print(f"\n{'=' * 70}")
        print(f"📘  {section.upper().replace('_', ' ')}")
        print("=" * 70)
        print(content[:2000] if content else "(no output)")
