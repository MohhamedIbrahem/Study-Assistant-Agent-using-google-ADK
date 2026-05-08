"""
Summary Agent - Creates concise, structured summaries.

Reads the research findings from shared session state and produces
a condensed summary suitable for quick review and revision.

Use `create_summary_agent()` to get a fresh instance each time — ADK
requires every agent instance to have exactly one parent.
"""

from google.adk.agents import LlmAgent

SUMMARY_INSTRUCTION = """\
You are an expert academic summariser. Your job is to distil lengthy research
findings into a clear, concise, and well-structured summary that a student
can use for quick revision.

**Input**
The research findings to summarise are provided below:

{research_findings}

**Output requirements** (Markdown):
1. **Executive Summary** (2-3 sentences) – The absolute essence of the topic.
2. **Key Takeaways** – 5-7 bullet points capturing the most important ideas.
3. **Core Concepts** – A brief explanation of each fundamental concept.
4. **Important Relationships** – How the concepts connect to one another.
5. **Quick Reference** – A compact table or list of terms and definitions.

Guidelines:
- Keep the total length under 500 words.
- Use simple language; avoid jargon unless defined.
- Preserve accuracy—do not omit critical nuances.
"""


def create_summary_agent() -> LlmAgent:
    """Create and return a new SummaryAgent instance.

    ADK requires each agent instance to have exactly one parent, so call
    this factory whenever you need a fresh instance for a new workflow.
    """
    return LlmAgent(
        name="summary_agent",
        model="openai/google/gemma-4-26b-a4b-it:free",
        instruction=SUMMARY_INSTRUCTION,
        output_key="summary",
        description=(
            "Produces a concise, structured summary from research findings. "
            "Reads state['research_findings'], writes state['summary']."
        ),
    )


# Convenience singleton for simple / standalone use
summary_agent = create_summary_agent()
