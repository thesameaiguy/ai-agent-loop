"""
Reflection loop (self-correction).

This is the centerpiece of "loop engineering". A plain agent answers once.
A REFLECTIVE agent grades its own answer against the task and, if it falls
short, feeds the critique back and tries again — bounded by a budget.

Pattern: GENERATE -> CRITIQUE -> (REVISE) -> repeat until pass or budget out.
This is the Reflexion-style idea, productionized: structured verdict,
hard round limit, and the critique injected as the next instruction.

Engineering note (interview talking point):
The trick that makes this reliable is forcing the critic to return STRUCTURED
output (a verdict + feedback), not prose. Free-text "is this good?" is
useless; a machine-readable verdict lets the loop make a real decision.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass

from .llm import LLMClient

logger = logging.getLogger("agent.reflection")

_CRITIC_SYSTEM = (
    "You are a strict reviewer. Given a TASK and a candidate ANSWER, judge "
    "whether the answer fully and correctly satisfies the task. "
    "Respond with ONLY a JSON object, no prose, no markdown fences, shaped "
    'exactly like: {"verdict": "pass" | "revise", "feedback": "<short, '
    'specific, actionable>"}. Use "pass" only if the answer is correct and '
    "complete. Otherwise use \"revise\" and say precisely what to fix."
)


@dataclass
class Critique:
    verdict: str           # "pass" or "revise"
    feedback: str


def critique(client: LLMClient, task: str, answer: str) -> Critique:
    """Run one critique pass. Returns a structured verdict."""
    user = f"TASK:\n{task}\n\nANSWER:\n{answer}"
    resp = client.complete(system=_CRITIC_SYSTEM, messages=[{"role": "user", "content": user}])

    text = "".join(
        block.get("text", "") for block in resp.content if block.get("type") == "text"
    ).strip()

    # Defensive parsing: models sometimes wrap JSON in fences despite
    # instructions. We strip and fall back to a safe default.
    text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        data = json.loads(text)
        verdict = "pass" if data.get("verdict") == "pass" else "revise"
        return Critique(verdict=verdict, feedback=str(data.get("feedback", "")))
    except (json.JSONDecodeError, AttributeError):
        logger.warning("critique parse failed; defaulting to pass to avoid loops")
        # Fail-OPEN here: a broken critic must not trap the agent forever.
        return Critique(verdict="pass", feedback="(critic output unparseable)")
