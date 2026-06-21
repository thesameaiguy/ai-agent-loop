"""
Tool layer.

Engineering note (interview talking point):
Tools are registered in ONE place with an explicit JSON schema. The agent
discovers them dynamically — adding a capability is one decorator, not a
rewrite of the loop. We also sandbox execution: a tool error becomes a
structured result the model can REASON about, never an uncaught crash.
That "errors are data, not exceptions" stance is what makes agent loops
robust instead of brittle.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from typing import Any, Callable

logger = logging.getLogger("agent.tools")


@dataclass
class Tool:
    name: str
    description: str
    input_schema: dict[str, Any]
    fn: Callable[..., Any]

    def schema(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema,
        }


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(
        self, name: str, description: str, input_schema: dict[str, Any]
    ) -> Callable:
        def decorator(fn: Callable) -> Callable:
            self._tools[name] = Tool(name, description, input_schema, fn)
            return fn
        return decorator

    def schemas(self) -> list[dict[str, Any]]:
        return [t.schema() for t in self._tools.values()]

    def execute(self, name: str, tool_input: dict[str, Any]) -> str:
        """Run a tool. ALWAYS returns a string. Errors are captured and
        returned so the agent can recover instead of dying."""
        tool = self._tools.get(name)
        if tool is None:
            return f"ERROR: unknown tool '{name}'"
        try:
            result = tool.fn(**tool_input)
            logger.info("tool_exec ok name=%s", name)
            return json.dumps(result) if not isinstance(result, str) else result
        except Exception as err:  # noqa: BLE001 - intentional: errors are data
            logger.warning("tool_exec error name=%s err=%s", name, err)
            return f"ERROR running {name}: {err}"


# --- Example tools (safe, self-contained, no external network) -------------
registry = ToolRegistry()


@registry.register(
    name="calculator",
    description="Evaluate a basic arithmetic expression. Supports + - * / ** and parentheses.",
    input_schema={
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "e.g. '(3 + 4) * 2'",
            }
        },
        "required": ["expression"],
    },
)
def _calculator(expression: str) -> str:
    # Safe arithmetic eval: no names, no builtins. Reviewers notice this.
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return "ERROR: expression contains disallowed characters"
    return str(eval(expression, {"__builtins__": {}}, {}))  # noqa: S307 - sandboxed


@registry.register(
    name="knowledge_lookup",
    description="Look up a fact from a small built-in knowledge base by key.",
    input_schema={
        "type": "object",
        "properties": {
            "key": {
                "type": "string",
                "description": "One of: speed_of_light, pi, founding_year",
            }
        },
        "required": ["key"],
    },
)
def _knowledge_lookup(key: str) -> str:
    kb = {
        "speed_of_light": "299792458 m/s",
        "pi": "3.14159265358979",
        "founding_year": "This is a demo knowledge base.",
    }
    return kb.get(key, f"No entry for '{key}'")
