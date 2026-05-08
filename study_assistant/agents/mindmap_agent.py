"""
Mind-Map Agent - Generates a text-based mind map.

Reads research findings from shared session state and creates a
hierarchical, text-based mind map showing relationships between
concepts and sub-topics.

Use `create_mindmap_agent()` to get a fresh instance each time — ADK
requires every agent instance to have exactly one parent.
"""

from google.adk.agents import LlmAgent

MINDMAP_INSTRUCTION = """\
You are a visual-learning specialist. Your job is to transform research
findings into a structured, text-based mind map that reveals how all the
concepts relate to one another.

**Input**
The research material to map:

{research_findings}

**Output requirements** (Markdown):
Create a hierarchical mind map using the format below.

```
🧠 [MAIN TOPIC]
├── 📌 [Branch 1: Key Concept]
│   ├── 🔹 [Sub-concept 1a]
│   │   └── 💡 [Detail / Example]
│   ├── 🔹 [Sub-concept 1b]
│   │   └── 💡 [Detail / Example]
│   └── 🔹 [Sub-concept 1c]
│       └── 💡 [Detail / Example]
├── 📌 [Branch 2: Key Concept]
│   ├── 🔹 [Sub-concept 2a]
│   │   └── 💡 [Detail / Example]
│   └── 🔹 [Sub-concept 2b]
│       └── 💡 [Detail / Example]
├── 📌 [Branch 3: Key Concept]
│   ├── 🔹 [Sub-concept 3a]
│   └── 🔹 [Sub-concept 3b]
├── 📌 [Branch 4: Applications]
│   ├── 🔹 [Application 1]
│   └── 🔹 [Application 2]
└── 📌 [Branch 5: Key Relationships]
    ├── 🔗 [Concept A] ↔ [Concept B]: [relationship]
    └── 🔗 [Concept C] → [Concept D]: [relationship]
```

Guidelines:
- Include **at least 5 main branches** covering the major themes.
- Go **at least 3 levels deep** for important branches.
- Use emoji prefixes consistently for visual scanning.
- Highlight cross-cutting relationships with 🔗.
- Keep labels concise but informative.
"""


def create_mindmap_agent() -> LlmAgent:
    """Create and return a new MindMapAgent instance.

    ADK requires each agent instance to have exactly one parent, so call
    this factory whenever you need a fresh instance for a new workflow.
    """
    return LlmAgent(
        name="mindmap_agent",
        model="openai/google/gemma-4-26b-a4b-it:free",
        instruction=MINDMAP_INSTRUCTION,
        output_key="mindmap",
        description=(
            "Generates a text-based mind map from the research findings. "
            "Reads state['research_findings'], writes state['mindmap']."
        ),
    )


# Convenience singleton for simple / standalone use
mindmap_agent = create_mindmap_agent()
