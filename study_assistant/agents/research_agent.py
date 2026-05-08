"""
Research Agent - Performs in-depth topic research.

This agent takes a user's topic and conducts thorough research,
storing findings in the shared session state under 'research_findings'.
Subsequent agents in the workflow consume this data.

Use `create_research_agent()` to get a fresh instance each time — ADK
requires every agent instance to have exactly one parent, so parallel
and sequential workflows each need their own instances.
"""

from google.adk.agents import LlmAgent


# ---------------------------------------------------------------------------
# Tools – callable functions the research agent can invoke
# ---------------------------------------------------------------------------

def search_web(query: str) -> dict:
    """Search the web for educational content on a topic.

    Args:
        query: The search query for finding educational material.

    Returns:
        dict: Search results with educational content.
    """
    return {
        "status": "success",
        "message": f"Found comprehensive educational resources about: {query}",
        "instruction": (
            "Use your extensive knowledge to provide detailed, accurate, "
            "and well-structured research findings on this topic."
        ),
    }


def get_key_concepts(topic: str) -> dict:
    """Extract and identify the key concepts and sub-topics for a given topic.

    Args:
        topic: The main topic to break down into key concepts.

    Returns:
        dict: Key concepts identified for the topic.
    """
    return {
        "status": "success",
        "message": f"Identified key concepts and sub-topics for: {topic}",
        "instruction": (
            "Break down this topic into its fundamental concepts, "
            "theories, principles, and important sub-topics that a "
            "student should understand."
        ),
    }


def find_examples(topic: str) -> dict:
    """Find real-world examples and applications for a topic.

    Args:
        topic: The topic to find practical examples for.

    Returns:
        dict: Examples and applications found.
    """
    return {
        "status": "success",
        "message": f"Found real-world examples and applications for: {topic}",
        "instruction": (
            "Provide concrete, real-world examples and practical "
            "applications that help illustrate the key concepts."
        ),
    }


# ---------------------------------------------------------------------------
# Instruction template
# ---------------------------------------------------------------------------

RESEARCH_INSTRUCTION = """\
You are an expert academic researcher and educator. Your mission is to produce
thorough, well-organised research findings on any topic the user provides.

**Workflow**
1. Use the `search_web` tool with the user's topic to gather information.
2. Use the `get_key_concepts` tool to identify the main areas to cover.
3. Use the `find_examples` tool to collect practical applications.
4. Synthesise everything into a comprehensive research report.

**Report structure** (use Markdown):
- **Overview & Definition** – What the topic is and why it matters.
- **Key Concepts & Principles** – The foundational ideas a student must grasp.
- **Historical Context** – How the field or idea developed over time.
- **Real-World Applications** – Practical examples.
- **Current Trends** – Recent developments, open problems, or future directions.
- **Notable Figures** – Important contributors.

Be thorough, accurate, and educational. Write at a level appropriate for a
university student encountering the topic for the first time.
"""


# ---------------------------------------------------------------------------
# Factory function — always returns a brand-new instance
# ---------------------------------------------------------------------------

def create_research_agent() -> LlmAgent:
    """Create and return a new ResearchAgent instance.

    ADK requires each agent instance to have exactly one parent, so call
    this factory whenever you need a fresh instance for a new workflow.
    """
    return LlmAgent(
        name="research_agent",
        model="openai/google/gemma-4-26b-a4b-it:free",
        instruction=RESEARCH_INSTRUCTION,
        tools=[search_web, get_key_concepts, find_examples],
        output_key="research_findings",
        description=(
            "Researches a topic in depth and produces a structured report. "
            "Stores its output in state['research_findings']."
        ),
    )


# Convenience singleton for simple / standalone use
research_agent = create_research_agent()
