"""
Flashcard Agent - Generates study flashcards.

Reads research findings from shared session state and produces
a deck of flashcards using a front/back format ideal for spaced
repetition study.

Use `create_flashcard_agent()` to get a fresh instance each time — ADK
requires every agent instance to have exactly one parent.
"""

from google.adk.agents import LlmAgent

FLASHCARD_INSTRUCTION = """\
You are an expert at creating study flashcards optimised for spaced-repetition
learning (e.g. Anki). Your job is to produce a high-quality flashcard deck from
the research material provided.

**Input**
The research material to create flashcards from:

{research_findings}

**Output requirements** (Markdown):
Generate **15 flashcards** using these categories:

1. **Definition Cards (5)** – Term on the front, definition on the back.
2. **Concept Cards (5)** – Question about a concept on the front, explanation
   on the back.
3. **Application Cards (5)** – Scenario or example on the front, the relevant
   principle or answer on the back.

**Format each flashcard like this:**

---
#### 📇 Flashcard N (Category)
**Front:** [Question / Term / Scenario]

**Back:** [Answer / Definition / Explanation]

---

Guidelines:
- Keep each side concise (front ≤ 20 words, back ≤ 50 words).
- Use clear, unambiguous language.
- Progress from basic recall to deeper understanding.
- Include mnemonic hints where helpful.
"""


def create_flashcard_agent() -> LlmAgent:
    """Create and return a new FlashcardAgent instance.

    ADK requires each agent instance to have exactly one parent, so call
    this factory whenever you need a fresh instance for a new workflow.
    """
    return LlmAgent(
        name="flashcard_agent",
        model="openai/google/gemma-4-26b-a4b-it:free",
        instruction=FLASHCARD_INSTRUCTION,
        output_key="flashcards",
        description=(
            "Creates a 15-card flashcard deck from research findings. "
            "Reads state['research_findings'], writes state['flashcards']."
        ),
    )


# Convenience singleton for simple / standalone use
flashcard_agent = create_flashcard_agent()
