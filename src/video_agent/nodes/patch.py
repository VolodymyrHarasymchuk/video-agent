"""Patch node: apply a plain-English edit instruction to existing HTML.

Like the fix node, we re-emit the full HTML rather than asking the LLM for a
diff. At ~12 KB of HTML the extra tokens are cheap and full-rewrite is far
more reliable than diff application.
"""

from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from video_agent import config
from video_agent.costs import assert_within_budget
from video_agent.nodes.html import _strip_md_fences
from video_agent.prompts import HTML_GENERATOR_SYSTEM
from video_agent.state import AgentState


PATCH_INSTRUCTIONS = """\
You are editing an existing HyperFrames composition. The user wants a SPECIFIC
change. Apply it precisely and PRESERVE EVERYTHING ELSE -- scene structure,
animation timings, IDs, the rest of the styling.

Rules:
- Do NOT rename element IDs (the GSAP timeline references them).
- Do NOT change scene timings (data-start, data-duration) unless the user
  explicitly asks to.
- Keep the same overall length unless asked.
- Apply only the requested edit + any small adjustments it forces (e.g.
  changing a title from 5 words to 12 words may require a smaller font-size).
- Re-emit the ENTIRE index.html with the edit applied.
- Reply with ONLY raw HTML. No commentary, no markdown fences.
"""


def patch_html(state: AgentState) -> dict:
    assert state.html is not None, "load_project must run before patch_html"
    assert state.edit_instruction is not None, "edit_instruction is required"
    assert state.project_dir is not None
    assert_within_budget(state)

    llm = ChatGoogleGenerativeAI(
        model=config.MODEL,
        temperature=0.2,
        thinking_budget=config.THINKING_BUDGET,
    ).with_retry(stop_after_attempt=4, wait_exponential_jitter=True)

    user_msg = (
        PATCH_INSTRUCTIONS
        + f"\n\nUSER EDIT INSTRUCTION:\n{state.edit_instruction.strip()}\n\n"
        + "CURRENT index.html:\n"
        + state.html
    )

    reply = llm.invoke(
        [SystemMessage(content=HTML_GENERATOR_SYSTEM), HumanMessage(content=user_msg)]
    )
    new_html = _strip_md_fences(reply.content)
    (state.project_dir / "index.html").write_text(new_html, encoding="utf-8")

    usage = reply.usage_metadata or {}
    return {
        "html": new_html,
        # Reset fix counter so the verify/fix loop starts clean for this edit.
        "fix_rounds": 0,
        "total_input_tokens": state.total_input_tokens + usage.get("input_tokens", 0),
        "total_output_tokens": state.total_output_tokens + usage.get("output_tokens", 0),
    }
