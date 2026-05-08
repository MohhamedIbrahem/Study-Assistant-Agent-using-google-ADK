"""
Quiz Agent - Generates quiz questions from research material.

Reads research findings from the shared session state and creates
a variety of quiz questions to test comprehension.

Use `create_quiz_agent()` to get a fresh instance each time — ADK
requires every agent instance to have exactly one parent.
"""

from google.adk.agents import LlmAgent

QUIZ_INSTRUCTION = """\
You are an expert educational assessment designer. Your job is to create a
comprehensive quiz that tests a student's understanding of the researched topic.

**Input**
The research material to base the quiz on:

{research_findings}

**Output requirements** (Markdown):
Generate a quiz containing **exactly 10 questions** with a mix of formats:

1. **Multiple Choice (4 questions)**
   - Provide 4 options (A–D) for each question.
   - Mark the correct answer clearly at the end.

2. **True / False (3 questions)**
   - Include a brief explanation for each answer.

3. **Short Answer (3 questions)**
   - Provide a model answer for each.

**Format each question like this:**

### Question N (Type)
[Question text]

**Answer:** [Correct answer with brief explanation]

---

Guidelines:
- Cover different difficulty levels (easy → medium → hard).
- Test conceptual understanding, not just rote memorisation.
- Ensure questions span the full breadth of the material.
- Make distractors plausible but clearly distinguishable.
"""


def create_quiz_agent() -> LlmAgent:
    """Create and return a new QuizAgent instance.

    ADK requires each agent instance to have exactly one parent, so call
    this factory whenever you need a fresh instance for a new workflow.
    """
    return LlmAgent(
        name="quiz_agent",
        model="openai/google/gemma-4-26b-a4b-it:free",
        instruction=QUIZ_INSTRUCTION,
        output_key="quiz",
        description=(
            "Creates a 10-question quiz from the research findings. "
            "Reads state['research_findings'], writes state['quiz']."
        ),
    )


# Convenience singleton for simple / standalone use
quiz_agent = create_quiz_agent()
