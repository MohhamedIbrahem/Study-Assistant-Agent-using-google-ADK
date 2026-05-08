"""
Study Assistant Agents Module.

Contains specialized LLM agents for different study tasks:
- ResearchAgent: Researches topics in depth
- SummaryAgent: Creates concise summaries
- QuizAgent: Generates quiz questions
- FlashcardAgent: Creates flashcard decks
- MindMapAgent: Generates text-based mind maps
"""

from study_assistant.agents.research_agent import research_agent
from study_assistant.agents.summary_agent import summary_agent
from study_assistant.agents.quiz_agent import quiz_agent
from study_assistant.agents.flashcard_agent import flashcard_agent
from study_assistant.agents.mindmap_agent import mindmap_agent

__all__ = [
    "research_agent",
    "summary_agent",
    "quiz_agent",
    "flashcard_agent",
    "mindmap_agent",
]
