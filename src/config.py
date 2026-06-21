"""
Central configuration.

Engineering note (interview talking point):
We keep all tunable knobs in ONE place and read them from the environment.
This is the difference between a notebook hack and a production system —
a reviewer can change behavior without touching the agent logic, and the
same code runs in dev, CI, and prod just by swapping env vars.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    # --- Model / provider ---
    # The model string is intentionally NOT hardcoded in the loop.
    # Check the current Anthropic model names in the official docs and set
    # MODEL in your .env. Defaults to a Claude Sonnet model.
    model: str = os.getenv("MODEL", "claude-sonnet-4-5")
    api_key: str = os.getenv("ANTHROPIC_API_KEY", "")

    # --- Loop budgets (this is the heart of "loop engineering") ---
    # Every loop MUST have a hard ceiling. An agent without a budget is a
    # bug that bills your credit card. These are the safety rails.
    max_agent_steps: int = int(os.getenv("MAX_AGENT_STEPS", "8"))
    max_reflection_rounds: int = int(os.getenv("MAX_REFLECTION_ROUNDS", "2"))
    max_tool_errors: int = int(os.getenv("MAX_TOOL_ERRORS", "3"))

    # --- LLM call settings ---
    max_tokens: int = int(os.getenv("MAX_TOKENS", "1024"))
    temperature: float = float(os.getenv("TEMPERATURE", "0.0"))

    # --- Retry policy for transient API failures ---
    max_retries: int = int(os.getenv("MAX_RETRIES", "3"))
    retry_base_delay: float = float(os.getenv("RETRY_BASE_DELAY", "1.0"))


settings = Settings()
