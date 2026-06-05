"""Fix node: hand the current HTML + error list to the LLM, get a patched HTML back.

We re-emit the WHOLE file (not a diff). LLMs are unreliable at producing
valid unified diffs against ~10KB HTML; full-rewrite is more tokens but
vastly fewer failures.
"""

from __future__ import annotations

import json
import logging

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from video_agent import config
from video_agent.costs import assert_within_budget
from video_agent.icons import get_icon_defs_html
from video_agent.nodes.html import _force_line_paths_fill_none, _strip_md_fences
from video_agent.prompts import HTML_GENERATOR_SYSTEM
from video_agent.state import AgentState

log = logging.getLogger(__name__)


FIX_INSTRUCTIONS = """\
You previously produced a HyperFrames composition. Lint or layout-inspect
flagged the following errors. Produce a COMPLETE new index.html that fixes
ALL listed errors while preserving the design intent and scene structure.

PRESERVE all per-scene visual elements: cards, metric grids, flow boxes,
benefit pills, CTA buttons, ghost words, glow overlays, decorative dots.
DO NOT strip decoration to fix layout errors -- only resize, reposition, or
add `data-layout-allow-overflow` to elements that genuinely don't fit.

Common fixes:
- Text overflowing its container: reduce font-size or wrap to two lines.
- Text outside the 1080x1920 canvas: tighten margins, never put readable text in negative coordinates.
- Word-reveal .wr wrappers and decorative ghost-word elements: add `data-layout-allow-overflow`.
- Missing data-composition-id, data-duration, or class="clip": add them.
- Missing window.__timelines["main"] registration: add it.

Reply with ONLY the raw HTML. No commentary, no markdown fences.
"""


def fix_html(state: AgentState) -> dict:
    assert state.html is not None
    assert state.lint_findings is not None
    assert state.project_dir is not None
    assert_within_budget(state)

    errors = state.lint_findings.get("errors", [])
    log.info("fix_start", extra={"round": state.fix_rounds + 1, "errors": len(errors)})

    llm = ChatGoogleGenerativeAI(
        model=config.MODEL,
        temperature=0.2,
        thinking_budget=config.THINKING_BUDGET,
    ).with_retry(stop_after_attempt=4, wait_exponential_jitter=True)

    user_msg = (
        FIX_INSTRUCTIONS
        + "\n\nERRORS:\n"
        + json.dumps(errors[:40], indent=2)  # cap to keep prompt small
        + "\n\nCURRENT index.html:\n"
        + state.html
    )

    reply = llm.invoke(
        [SystemMessage(content=HTML_GENERATOR_SYSTEM), HumanMessage(content=user_msg)]
    )
    new_html = _strip_md_fences(reply.content)
    new_html = _force_line_paths_fill_none(new_html)
    icon_defs = get_icon_defs_html()
    if "<body>" in new_html:
        new_html = new_html.replace("<body>", "<body>\n" + icon_defs, 1)
    elif '<div id="root"' in new_html and icon_defs not in new_html:
        new_html = new_html.replace('<div id="root"', icon_defs + '\n<div id="root"', 1)

    (state.project_dir / "index.html").write_text(new_html, encoding="utf-8")

    usage = reply.usage_metadata or {}
    return {
        "html": new_html,
        "fix_rounds": state.fix_rounds + 1,
        "total_input_tokens": state.total_input_tokens + usage.get("input_tokens", 0),
        "total_output_tokens": state.total_output_tokens + usage.get("output_tokens", 0),
    }
