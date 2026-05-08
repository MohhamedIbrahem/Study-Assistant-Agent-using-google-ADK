# 📚 Study Assistant Agent — Google ADK

A **multi-agent study assistant** built with [Google Agent Development Kit (ADK)](https://google.github.io/adk-docs/) that generates comprehensive study materials from any topic.

The project demonstrates three core ADK patterns:
- **Sequential workflow** orchestration
- **Parallel workflow** orchestration
- **Agent communication** via shared session state

---

## 🏗️ Architecture

```
                          ┌─────────────┐
                          │  User Input  │
                          │  (topic)     │
                          └──────┬───────┘
                                 │
              ┌──────────────────┴──────────────────┐
              ▼                                      ▼
    ┌─────────────────┐                   ┌─────────────────┐
    │   SEQUENTIAL    │                   │    PARALLEL      │
    │   WORKFLOW      │                   │    WORKFLOW      │
    └────────┬────────┘                   └────────┬────────┘
             │                                     │
    ┌────────▼────────┐                   ┌────────▼────────┐
    │ 1. Research      │                   │ 1. Research      │
    │    Agent         │                   │    Agent         │
    ├──────────────────┤                   ├──────────────────┤
    │ 2. Summary       │                   │ 2. Run in        │
    │    Agent         │                   │    PARALLEL:     │
    ├──────────────────┤                   │  ┌─ Summary     │
    │ 3. Quiz          │                   │  ├─ Quiz        │
    │    Agent         │                   │  ├─ Flashcards  │
    ├──────────────────┤                   │  └─ Mind Map    │
    │ 4. Flashcard     │                   └──────────────────┘
    │    Agent         │
    ├──────────────────┤
    │ 5. Mind Map      │
    │    Agent         │
    └──────────────────┘
```

---

## 🤖 Agents

| Agent | Purpose | State Key | Tools |
|-------|---------|-----------|-------|
| **Research Agent** | Deep-dives into a topic | `research_findings` | `search_web`, `get_key_concepts`, `find_examples` |
| **Summary Agent** | Creates concise summaries | `summary` | — |
| **Quiz Agent** | Generates 10 quiz questions | `quiz` | — |
| **Flashcard Agent** | Produces 15 flashcards | `flashcards` | — |
| **Mind Map Agent** | Builds text-based mind maps | `mindmap` | — |

---

## 🔄 Workflows

### Sequential Flow (`SequentialAgent`)
Agents execute **one after another** in a fixed pipeline. Each agent can build on the output of the previous one through shared session state.

```python
from google.adk.agents import SequentialAgent

sequential_pipeline = SequentialAgent(
    name="sequential_study_pipeline",
    sub_agents=[research, summary, quiz, flashcards, mindmap],
)
```

**Best for:** Thorough, coherent study packages where each section informs the next.

### Parallel Flow (`ParallelAgent`)
Research runs first (it must), then the remaining four agents run **concurrently**.

```python
from google.adk.agents import ParallelAgent, SequentialAgent

parallel_block = ParallelAgent(
    name="parallel_generation",
    sub_agents=[summary, quiz, flashcards, mindmap],
)

pipeline = SequentialAgent(
    name="parallel_study_pipeline",
    sub_agents=[research, parallel_block],
)
```

**Best for:** Speed — all four downstream agents generate output simultaneously.

---

## 🔗 Agent Communication & Shared State

Agents communicate through **shared session state**, which acts as a whiteboard:

1. **Writing** — Each agent sets `output_key="key_name"` so its response is stored in `state["key_name"]`.
2. **Reading** — Downstream agents reference state in their instructions using `{key_name}` template syntax.

```
┌──────────────┐    state["research_findings"]    ┌──────────────┐
│  Research    │ ──────────────────────────────►  │  Summary     │
│  Agent       │                                  │  Agent       │
│  output_key= │    state["research_findings"]    ├──────────────┤
│  "research_  │ ──────────────────────────────►  │  Quiz Agent  │
│   findings"  │                                  ├──────────────┤
│              │ ──────────────────────────────►  │  Flashcard   │
│              │                                  ├──────────────┤
│              │ ──────────────────────────────►  │  Mind Map    │
└──────────────┘                                  └──────────────┘
```

---

## 📁 Project Structure

```
study_assistant/
│
├── agents/
│   ├── __init__.py            # Agent exports
│   ├── research_agent.py      # 🔬 Topic research with tools
│   ├── summary_agent.py       # 📝 Concise summaries
│   ├── quiz_agent.py          # ❓ Quiz generation
│   ├── flashcard_agent.py     # 📇 Flashcard decks
│   └── mindmap_agent.py       # 🧠 Text-based mind maps
│
├── workflows/
│   ├── __init__.py            # Workflow exports
│   ├── sequential_flow.py     # 🔄 Linear pipeline
│   └── parallel_flow.py       # ⚡ Concurrent generation
│
├── __init__.py
├── main.py                    # 🚀 CLI entry point
│
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.9+
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

### 2. Installation

```bash
# Clone & enter the project
cd "Study Assistant Agent using google ADK"

# Create a virtual environment
python -m venv .venv

# Activate it
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your API key
# OPENAI_API_KEY=your-actual-api-key
```

### 4. Run

```bash
# Interactive mode (prompts for topic & workflow choice)
python -m study_assistant.main

# Single-shot with arguments
python -m study_assistant.main --topic "Quantum Computing" --mode sequential

# Parallel mode with file saving
python -m study_assistant.main -t "Neural Networks" -m parallel --save
```

---

## 📋 CLI Options

| Flag | Description | Default |
|------|-------------|---------|
| `--topic`, `-t` | Topic to study | *(interactive)* |
| `--mode`, `-m` | `sequential` or `parallel` | `sequential` |
| `--save`, `-s` | Save output to Markdown files | `false` |
| `--output-dir`, `-o` | Directory for saved files | `./output/` |

---

## 🧪 Example Output

```bash
$ python -m study_assistant.main --topic "Photosynthesis" --mode parallel

╔══════════════════════════════════════════════════════════════════╗
║     📚  STUDY ASSISTANT  —  Powered by Google ADK + Gemini       ║
╚══════════════════════════════════════════════════════════════════╝

📖  Topic: Photosynthesis
⚙   Mode:  parallel

⚡  PARALLEL WORKFLOW — Research first, then generate concurrently …

▶  Agent: research_agent
   … Found comprehensive educational resources about: Photosynthesis …

▶  Agent: summary_agent      ┐
▶  Agent: quiz_agent          │  ← running in parallel
▶  Agent: flashcard_agent     │
▶  Agent: mindmap_agent      ┘

✅  STUDY MATERIALS READY
⏱  Total time: 12.4s

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  🔬  RESEARCH FINDINGS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  [detailed research content ...]

  📝  SUMMARY       [concise summary ...]
  ❓  QUIZ          [10 questions ...]
  📇  FLASHCARDS    [15 flashcards ...]
  🧠  MIND MAP      [hierarchical map ...]
```

---

## 🔑 Key Concepts Demonstrated

### 1. `LlmAgent` — The Thinking Unit
Each agent wraps a Gemini model with domain-specific instructions and optional tools.

### 2. `SequentialAgent` — Ordered Pipeline
Runs sub-agents in a fixed order; each can read state written by its predecessor.

### 3. `ParallelAgent` — Concurrent Execution
Runs sub-agents simultaneously for independent tasks that share the same input.

### 4. Shared Session State — The Communication Bus
Agents write via `output_key` and read via `{state_key}` template variables in instructions, creating a shared-nothing communication pattern.

### 5. `Runner` + `InMemorySessionService` — The Execution Engine
Manages the agent lifecycle, session persistence, and event streaming.

---

## 📄 License

MIT
