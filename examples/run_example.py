"""
Minimal runnable example.

    python -m examples.run_example "What is 128 * 4, then minus 12?"
"""

from __future__ import annotations

import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agent import Agent  # noqa: E402

logging.basicConfig(level=logging.INFO)


def main() -> None:
    task = sys.argv[1] if len(sys.argv) > 1 else (
        "What is the speed of light? Look it up, then tell me."
    )
    agent = Agent()
    result = agent.run(task)

    print("\n" + "=" * 60)
    print("ANSWER:", result.answer)
    print("-" * 60)
    print(f"agentic steps     : {result.steps}")
    print(f"reflection rounds : {result.reflection_rounds}")
    print(f"stop reason       : {result.stop_reason}")
    print(f"token usage       : {result.usage}")
    print("=" * 60)


if __name__ == "__main__":
    main()
