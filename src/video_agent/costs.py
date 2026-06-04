"""Token -> USD math and a hard budget gate.

Every LLM-using node calls `assert_within_budget(state)` before invoking the
model, so we fail fast if a run is about to blow past `MAX_USD_PER_VIDEO`.
"""

from __future__ import annotations

from video_agent import config
from video_agent.state import AgentState


class BudgetExceeded(RuntimeError):
    """Raised when cumulative LLM spend would exceed the per-video cap."""


def tokens_to_usd(input_tokens: int, output_tokens: int) -> float:
    return (
        input_tokens / 1_000_000 * config.PRICE_PER_MTOK_INPUT
        + output_tokens / 1_000_000 * config.PRICE_PER_MTOK_OUTPUT
    )


def current_usd(state: AgentState) -> float:
    return tokens_to_usd(state.total_input_tokens, state.total_output_tokens)


def assert_within_budget(state: AgentState) -> None:
    spent = current_usd(state)
    if spent >= config.MAX_USD_PER_VIDEO:
        raise BudgetExceeded(
            f"Cost cap reached: spent ${spent:.4f} >= cap ${config.MAX_USD_PER_VIDEO:.4f}"
        )
