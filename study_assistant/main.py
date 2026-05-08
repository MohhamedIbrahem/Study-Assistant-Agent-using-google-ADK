#!/usr/bin/env python3
"""
Study Assistant — main entry point.

A multi-agent study helper built with Google ADK that can:
  • Research any topic in depth
  • Generate concise summaries
  • Create quiz questions
  • Produce flashcard decks
  • Build text-based mind maps

Supports two workflow modes:
  1. **Sequential** – agents run one after another (complete & coherent).
  2. **Parallel**   – research first, then remaining agents run concurrently
                      (faster).

Usage:
    python -m study_assistant.main
    python -m study_assistant.main --topic "Quantum Computing" --mode parallel

Environment:
    OPENAI_API_KEY  – Required. Your Gemini API key from Google AI Studio.
    OPENAI_BASE_URL  – Required. The base URL for the OpenRouter API.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

# Load .env from project root
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from study_assistant.workflows.sequential_flow import run_sequential_workflow
from study_assistant.workflows.parallel_flow import run_parallel_workflow

# ────────────────────────────────────────────────────────────────────
# Display helpers
# ────────────────────────────────────────────────────────────────────

SECTION_ICONS = {
    "research_findings": "🔬",
    "summary": "📝",
    "quiz": "❓",
    "flashcards": "📇",
    "mindmap": "🧠",
}


def _print_banner() -> None:
    print(r"""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║     📚  STUDY ASSISTANT  —  Powered by Google ADK + Gemini       ║
║                                                                  ║
║     Multi-Agent Study Material Generator                         ║
║     Sequential & Parallel Workflow Orchestration                 ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
""")


def _print_results(results: dict[str, str], elapsed: float) -> None:
    """Pretty-print the generated study materials."""
    print("\n")
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║                   ✅  STUDY MATERIALS READY                     ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    print(f"\n⏱  Total time: {elapsed:.1f}s\n")

    for key, content in results.items():
        icon = SECTION_ICONS.get(key, "📄")
        title = key.upper().replace("_", " ")
        print(f"\n{'━' * 70}")
        print(f"  {icon}  {title}")
        print(f"{'━' * 70}")
        if content:
            print(content)
        else:
            print("  (no output generated)")
        print()


def _save_results(results: dict[str, str], topic: str, output_dir: str) -> None:
    """Save each section to a separate Markdown file."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    safe_topic = topic.lower().replace(" ", "_")[:40]

    for key, content in results.items():
        if not content:
            continue
        filename = out / f"{safe_topic}_{key}.md"
        filename.write_text(content, encoding="utf-8")
        print(f"  💾  Saved: {filename}")


# ────────────────────────────────────────────────────────────────────
# Interactive mode
# ────────────────────────────────────────────────────────────────────

async def interactive_mode() -> None:
    """Run in interactive loop, prompting the user for topics."""
    _print_banner()

    while True:
        print("\n" + "─" * 50)
        topic = input("📖  Enter a topic to study (or 'quit' to exit): ").strip()
        if topic.lower() in ("quit", "exit", "q"):
            print("\n👋  Goodbye! Happy studying!")
            break
        if not topic:
            print("⚠  Please enter a topic.")
            continue

        print("\nChoose workflow mode:")
        print("  1️⃣   Sequential  (thorough, each step builds on the last)")
        print("  2️⃣   Parallel    (faster, independent generation)")
        mode = input("Enter 1 or 2 [default: 1]: ").strip()

        start = time.time()

        if mode == "2":
            results = await run_parallel_workflow(topic)
        else:
            results = await run_sequential_workflow(topic)

        elapsed = time.time() - start
        _print_results(results, elapsed)

        save = input("💾  Save results to files? (y/n) [n]: ").strip().lower()
        if save in ("y", "yes"):
            _save_results(results, topic, "output")
            print("  ✅  All files saved to ./output/")


# ────────────────────────────────────────────────────────────────────
# CLI entry point
# ────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Study Assistant – Multi-Agent Study Material Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--topic", "-t",
        type=str,
        default=None,
        help="Topic to study. If omitted, enters interactive mode.",
    )
    parser.add_argument(
        "--mode", "-m",
        choices=["sequential", "parallel"],
        default="sequential",
        help="Workflow mode: 'sequential' or 'parallel' (default: sequential).",
    )
    parser.add_argument(
        "--save", "-s",
        action="store_true",
        help="Save results to Markdown files in ./output/.",
    )
    parser.add_argument(
        "--output-dir", "-o",
        type=str,
        default="output",
        help="Directory for saved output files (default: ./output/).",
    )
    return parser.parse_args()


async def main() -> None:
    args = parse_args()

    # Validate API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌  OPENAI_API_KEY environment variable is not set.")
        print("   Set it in a .env file or export it in your shell:")
        print('   export OPENAI_API_KEY="your-key-here"')
        sys.exit(1)

    # Interactive mode when no topic provided
    if args.topic is None:
        await interactive_mode()
        return

    # Single-shot mode
    _print_banner()
    print(f"📖  Topic: {args.topic}")
    print(f"⚙   Mode:  {args.mode}")
    print()

    start = time.time()

    if args.mode == "parallel":
        results = await run_parallel_workflow(args.topic)
    else:
        results = await run_sequential_workflow(args.topic)

    elapsed = time.time() - start
    _print_results(results, elapsed)

    if args.save:
        _save_results(results, args.topic, args.output_dir)
        print("  ✅  All files saved.")


if __name__ == "__main__":
    asyncio.run(main())
