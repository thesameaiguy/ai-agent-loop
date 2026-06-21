"""
Eval loop — measure the agent over a test set.

Engineering note (interview talking point):
This is the loop that makes the other two improvable. Without an eval set,
"I tweaked the prompt and it feels better" is folklore. With it, you get a
pass rate you can move and defend. Bringing an eval harness to an AI
engineering interview is a strong signal — most candidates don't have one.

Run:  python -m evals.eval_runner
"""

from __future__ import annotations

import json
import logging
import os
import sys

# Allow running as a script from the project root.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agent import Agent  # noqa: E402

logging.basicConfig(level=logging.WARNING)

CASES_PATH = os.path.join(os.path.dirname(__file__), "cases.json")


def run_evals() -> int:
    with open(CASES_PATH, encoding="utf-8") as fh:
        cases = json.load(fh)

    agent = Agent()
    passed = 0

    print(f"Running {len(cases)} eval cases...\n")
    for case in cases:
        result = agent.run(case["task"])
        ok = case["expect_contains"] in result.answer
        passed += int(ok)
        status = "PASS" if ok else "FAIL"
        print(
            f"[{status}] {case['id']:<16} "
            f"steps={result.steps} reflect={result.reflection_rounds} "
            f"stop={result.stop_reason}"
        )
        if not ok:
            print(f"        got: {result.answer[:120]!r}")

    rate = passed / len(cases) if cases else 0.0
    print(f"\nPass rate: {passed}/{len(cases)} = {rate:.0%}")
    # Non-zero exit on regression makes this CI-friendly.
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    raise SystemExit(run_evals())
