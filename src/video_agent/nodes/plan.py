"""Planner node: segment the provided script into scenes.

INPUT  (from state, set by ingest_assets):
  script_text      : the prose narration
  total_duration   : exact audio length in seconds
  palette_hint     : optional palette key the caller wants

OUTPUT:
  plan : ScenePlan whose timings tile [0, total_duration]
"""

from __future__ import annotations

import logging

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from video_agent import config
from video_agent.costs import assert_within_budget
from video_agent.prompts import PLANNER_SYSTEM
from video_agent.state import AgentState, ScenePlan

log = logging.getLogger(__name__)


def plan_scenes(state: AgentState) -> dict:
    assert state.script_text, "script_text is required"
    assert state.total_duration is not None, "total_duration must be set by ingest"
    assert_within_budget(state)

    base_llm = ChatGoogleGenerativeAI(
        model=config.MODEL,
        temperature=0.4,
        thinking_budget=config.THINKING_BUDGET,
    )
    structured = base_llm.with_structured_output(ScenePlan, include_raw=True).with_retry(
        stop_after_attempt=4, wait_exponential_jitter=True
    )

    palette_note = (
        f"REQUIRED palette: {state.palette_hint}"
        if state.palette_hint
        else "Pick a palette that fits the script's tone."
    )

    user_msg = (
        f"TOTAL AUDIO DURATION: {state.total_duration:.2f} seconds\n"
        f"{palette_note}\n\n"
        f"SCRIPT (do not translate; quote verbatim in scene fields):\n"
        f"{state.script_text.strip()}\n\n"
        f"Produce the ScenePlan now. Sum of scene durations MUST equal "
        f"{state.total_duration:.2f} within +/- 0.3 seconds."
    )

    result = structured.invoke(
        [SystemMessage(content=PLANNER_SYSTEM), HumanMessage(content=user_msg)]
    )
    # `include_raw=True` returns {"raw": AIMessage, "parsed": ScenePlan|None,
    # "parsing_error": Exception|None}. `parsed` is None when the model's
    # output didn't validate against the schema.
    parsed = result.get("parsed") if isinstance(result, dict) else None
    raw = result.get("raw") if isinstance(result, dict) else None
    parsing_error = result.get("parsing_error") if isinstance(result, dict) else None
    usage = (raw.usage_metadata if raw is not None else None) or {}

    if parsed is None:
        # Always accumulate token cost even on failure so the budget gate sees it.
        log.error(
            "plan_parse_failed",
            extra={
                "parsing_error": repr(parsing_error)[:500],
                "raw_excerpt": str(raw.content)[:500] if raw is not None else "<no raw>",
                "in_tokens": usage.get("input_tokens", 0),
                "out_tokens": usage.get("output_tokens", 0),
            },
        )
        raise ValueError(
            "Planner returned output that did not validate against ScenePlan. "
            f"Underlying error: {parsing_error!r}. "
            "Common causes: model returned malformed JSON, scene timings did not "
            "sum to total_duration, or template field was not one of the allowed "
            "values. Re-run; if it persists, simplify the script or try a "
            "different VIDEO_AGENT_MODEL."
        )

    log.info(
        "plan_done",
        extra={
            "scenes": len(parsed.scenes),
            "templates": [s.template for s in parsed.scenes],
            "in_tokens": usage.get("input_tokens", 0),
            "out_tokens": usage.get("output_tokens", 0),
        },
    )
    return {
        "plan": parsed,
        "total_input_tokens": state.total_input_tokens + usage.get("input_tokens", 0),
        "total_output_tokens": state.total_output_tokens + usage.get("output_tokens", 0),
    }
