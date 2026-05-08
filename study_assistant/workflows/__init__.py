"""
Workflows Module.

Contains orchestration patterns for the study assistant agents:
- SequentialFlow: Research → Summary → Quiz → Flashcards → MindMap (linear)
- ParallelFlow: Research → (Summary | Quiz | Flashcards | MindMap) (concurrent)
"""

from study_assistant.workflows.sequential_flow import (
    sequential_study_agent,
    run_sequential_workflow,
)
from study_assistant.workflows.parallel_flow import (
    parallel_study_agent,
    run_parallel_workflow,
)

__all__ = [
    "sequential_study_agent",
    "run_sequential_workflow",
    "parallel_study_agent",
    "run_parallel_workflow",
]
