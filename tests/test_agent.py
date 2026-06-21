"""
Tests that run WITHOUT an API key, using a fake LLM client.

Engineering note (interview talking point):
You cannot unit-test an agent if it can only talk to a paid API. By coding
to the LLMClient interface, we inject a scripted fake and assert on loop
behavior deterministically — budgets, tool dispatch, reflection. Being able
to test agents offline is a senior-level signal.

Run:  python -m pytest -q   (or)   python tests/test_agent.py
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agent import Agent  # noqa: E402
from src.llm import LLMClient, LLMResponse  # noqa: E402


class ScriptedClient(LLMClient):
    """Returns a fixed sequence of responses, so loop behavior is deterministic."""

    def __init__(self, script: list[LLMResponse]) -> None:
        self.script = script
        self.i = 0

    def complete(self, system, messages, tools=None) -> LLMResponse:
        resp = self.script[min(self.i, len(self.script) - 1)]
        self.i += 1
        return resp


def test_direct_answer_no_tools() -> None:
    client = ScriptedClient([
        LLMResponse(content=[{"type": "text", "text": "The answer is 42."}],
                    stop_reason="end_turn"),
        # critic passes:
        LLMResponse(content=[{"type": "text", "text": '{"verdict":"pass","feedback":""}'}],
                    stop_reason="end_turn"),
    ])
    result = Agent(client=client).run("What is the answer?")
    assert "42" in result.answer
    assert result.stop_reason == "done"
    assert result.reflection_rounds == 0


def test_tool_call_then_answer() -> None:
    client = ScriptedClient([
        LLMResponse(
            content=[{"type": "tool_use", "id": "t1", "name": "calculator",
                      "input": {"expression": "2+2"}}],
            stop_reason="tool_use",
        ),
        LLMResponse(content=[{"type": "text", "text": "It is 4."}],
                    stop_reason="end_turn"),
        LLMResponse(content=[{"type": "text", "text": '{"verdict":"pass","feedback":""}'}],
                    stop_reason="end_turn"),
    ])
    result = Agent(client=client).run("What is 2+2?")
    assert "4" in result.answer
    assert result.steps == 2


def test_step_budget_enforced() -> None:
    # Always asks for a tool -> must hit the step budget and stop, not loop forever.
    forever_tool = LLMResponse(
        content=[{"type": "tool_use", "id": "t", "name": "calculator",
                  "input": {"expression": "1+1"}}],
        stop_reason="tool_use",
    )
    client = ScriptedClient([forever_tool])
    result = Agent(client=client).run("loop forever")
    assert result.stop_reason == "budget"


def test_reflection_triggers_revision() -> None:
    client = ScriptedClient([
        LLMResponse(content=[{"type": "text", "text": "Wrong answer."}],
                    stop_reason="end_turn"),
        # critic says revise:
        LLMResponse(content=[{"type": "text", "text": '{"verdict":"revise","feedback":"fix it"}'}],
                    stop_reason="end_turn"),
        # revised answer:
        LLMResponse(content=[{"type": "text", "text": "Correct answer."}],
                    stop_reason="end_turn"),
        # critic passes:
        LLMResponse(content=[{"type": "text", "text": '{"verdict":"pass","feedback":""}'}],
                    stop_reason="end_turn"),
    ])
    result = Agent(client=client).run("be correct")
    assert result.reflection_rounds == 1
    assert "Correct" in result.answer


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"ok  {name}")
    print("all tests passed")
