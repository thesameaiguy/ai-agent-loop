"""
Conversation state.

Engineering note (interview talking point):
The loop's state lives in one object, not in scattered globals. This makes
the agent testable (you can assert on the transcript) and serializable
(you can persist/resume a run). Small thing, but it signals you think about
state management — a top reason naive agents are impossible to debug.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Memory:
    messages: list[dict[str, Any]] = field(default_factory=list)

    def add_user(self, content: Any) -> None:
        self.messages.append({"role": "user", "content": content})

    def add_assistant(self, content: Any) -> None:
        self.messages.append({"role": "assistant", "content": content})

    def transcript(self) -> list[dict[str, Any]]:
        return list(self.messages)
