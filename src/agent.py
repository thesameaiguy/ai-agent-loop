"""
The agentic loop — the core control loop.

Three loops live in this project, and they are the whole point:

  1. AGENTIC LOOP (here): think -> act (tool) -> observe -> repeat, until the
     model stops asking for tools or the step budget runs out.
  2. REFLECTION LOOP (reflection.py): grade the final answer; if it fails,
     feed the critique back and re-enter the agentic loop.
  3. EVAL LOOP (evals/eval_runner.py): run the whole agent over a test set
     and measure a pass rate — so "did my change help?" is a number, not a vibe.

Engineering note (interview talking point):
Notice every loop has (a) a hard budget and (b) explicit stop conditions.
"When does it stop?" is THE question that separates an engineer who has
shipped agents from one who has only watched a demo.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from .config import settings
from .llm import AnthropicClient, LLMClient, UsageTracker
from .memory import Memory
from .reflection import critique
from .tools import registry

logger = logging.getLogger("agent.core")

_SYSTEM = (
    "You are a careful assistant. Use the available tools when they help you "
    "answer accurately. Think step by step. When you have the final answer, "
    "state it plainly without asking for more tools."
)


@dataclass
class AgentResult:
    answer: str
    steps: int
    reflection_rounds: int
    transcript: list[dict[str, Any]]
    usage: dict[str, int]
    stop_reason: str  # why the run ended: "done", "budget", "tool_errors"


class Agent:
    def __init__(self, client: LLMClient | None = None) -> None:
        self.usage = UsageTracker()
        self.client = client or AnthropicClient(usage=self.usage)

    # --- Loop 1: the agentic tool loop -----------------------------------
    def _run_agentic(self, memory: Memory) -> tuple[str, int, str]:
        """Drive think->act->observe until the model gives a final answer
        or we hit a budget. Returns (answer_text, steps_used, stop_reason)."""
        tool_errors = 0
        for step in range(settings.max_agent_steps):
            resp = self.client.complete(
                system=_SYSTEM,
                messages=memory.transcript(),
                tools=registry.schemas(),
            )
            memory.add_assistant(resp.content)

            if resp.stop_reason != "tool_use":
                # Model produced a final answer.
                answer = "".join(
                    b.get("text", "") for b in resp.content if b.get("type") == "text"
                ).strip()
                return answer, step + 1, "done"

            # Execute every requested tool and return the results together.
            tool_results = []
            for block in resp.content:
                if block.get("type") != "tool_use":
                    continue
                result = registry.execute(block["name"], block.get("input", {}))
                if result.startswith("ERROR"):
                    tool_errors += 1
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block["id"],
                    "content": result,
                })

            if tool_errors >= settings.max_tool_errors:
                logger.error("aborting: too many tool errors (%d)", tool_errors)
                return "(failed: repeated tool errors)", step + 1, "tool_errors"

            memory.add_user(tool_results)

        return "(failed: step budget exhausted)", settings.max_agent_steps, "budget"

    # --- Loops 1+2 composed: agentic loop wrapped in a reflection loop ----
    def run(self, task: str) -> AgentResult:
        memory = Memory()
        memory.add_user(task)

        answer, steps, stop_reason = self._run_agentic(memory)
        total_steps = steps
        rounds = 0

        # Loop 2: reflect and, if needed, send the agent back in.
        while rounds < settings.max_reflection_rounds and stop_reason == "done":
            verdict = critique(self.client, task, answer)
            if verdict.verdict == "pass":
                break
            rounds += 1
            logger.info("reflection round %d: revising. feedback=%s",
                        rounds, verdict.feedback)
            memory.add_user(
                "A reviewer flagged your answer. Revise it. "
                f"Feedback: {verdict.feedback}"
            )
            answer, steps, stop_reason = self._run_agentic(memory)
            total_steps += steps

        return AgentResult(
            answer=answer,
            steps=total_steps,
            reflection_rounds=rounds,
            transcript=memory.transcript(),
            usage=self.usage.summary(),
            stop_reason=stop_reason,
        )
