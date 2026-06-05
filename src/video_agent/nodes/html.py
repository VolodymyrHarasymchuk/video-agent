"""HTML generator node: ScenePlan -> index.html (without captions).

Captions are appended post-hoc by nodes/captions.py. This node only produces
the visual storyboard: per-scene label/title/accent/subtitle text and the
GSAP entrance + transition animations.

Audio is assumed already present at assets/audio.mp3 (ingest_assets put it there).
"""

from __future__ import annotations

import json
import logging
import re

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from video_agent import config
from video_agent.costs import assert_within_budget
from video_agent.icons import get_icon_defs_html
from video_agent.prompts import HTML_FEW_SHOT, HTML_GENERATOR_SYSTEM
from video_agent.state import AgentState

log = logging.getLogger(__name__)


def _extract_text(content) -> str:
    """Pull plain text out of an AIMessage.content that may be a list of parts.

    Newer Gemini models (3.5 Flash) return content as
    `[{"type": "text", "text": "..."}, ...]` even for plain replies.
    `str(content)` would serialize the Python list literally and corrupt the
    HTML. We must flatten the parts to a single string instead.
    """
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for p in content:
            if isinstance(p, str):
                parts.append(p)
            elif isinstance(p, dict):
                if p.get("type") == "text":
                    parts.append(str(p.get("text", "")))
        return "".join(parts)
    return str(content)


def _strip_md_fences(html) -> str:
    html = _extract_text(html).strip()
    m = re.match(r"^```(?:html)?\s*\n(.*?)\n```\s*$", html, re.DOTALL)
    return m.group(1).strip() if m else html


# A <path ...> tag that is clearly a line/arrow (has marker-end OR
# stroke-dasharray) but is missing any `fill=` attribute. Such a path defaults
# to fill:black and, if it bends, paints a solid black blob. We force fill=none.
_LINE_PATH_RX = re.compile(r"<path\b(?![^>]*\bfill=)[^>]*>", re.IGNORECASE)


def _force_line_paths_fill_none(html: str) -> str:
    """Inject fill="none" into stroked line/arrow <path> tags that lack a fill.

    Belt-and-suspenders against the SVG default-fill black-blob bug. Only
    touches paths that have marker-end or stroke-dasharray (always lines,
    never filled shapes), so we never break a legitimately-filled glyph.
    """

    def _patch(m: re.Match[str]) -> str:
        tag = m.group(0)
        if "marker-end" not in tag and "stroke-dasharray" not in tag:
            return tag
        # Insert fill="none" just before the closing '>' or '/>', preserving
        # whichever form the tag uses.
        if tag.endswith("/>"):
            return tag[:-2] + ' fill="none"/>'
        return tag[:-1] + ' fill="none">'

    return _LINE_PATH_RX.sub(_patch, html)


def _build_brief(state: AgentState) -> str:
    plan = state.plan
    assert plan is not None
    duration = state.total_duration or plan.total_duration

    scenes_payload = [
        {
            "id": s.id,
            "start": round(s.start, 2),
            "duration": round(s.duration, 2),
            "template": s.template,
            "label": s.label,
            "title": s.title,
            "accent": s.accent,
            "subtitle": s.subtitle,
            "quote": s.quote,
        }
        for s in plan.scenes
    ]

    return (
        f"THEME: {plan.theme}\n"
        f"PALETTE: {plan.palette}\n"
        f"TOTAL_DURATION: {duration:.2f} seconds\n"
        f"AUDIO: include the <audio> element with src='assets/audio.mp3' "
        f"and the exact total duration.\n"
        f"For each scene, USE THE TEMPLATE markup pattern (data-card, "
        f"metric-grid, flow, social-proof, benefit-pills, hook, cta). Do NOT "
        f"render scenes as plain text blocks -- each scene gets its own shape.\n"
        f"SCENES (JSON):\n{json.dumps(scenes_payload, indent=2, ensure_ascii=False)}\n\n"
        "Produce the full index.html. Reply with HTML only."
    )


def generate_html(state: AgentState) -> dict:
    assert state.project_dir is not None
    assert state.plan is not None
    assert_within_budget(state)

    llm = ChatGoogleGenerativeAI(
        model=config.MODEL,
        temperature=0.4,
        thinking_budget=config.THINKING_BUDGET,
    ).with_retry(stop_after_attempt=4, wait_exponential_jitter=True)
    brief = _build_brief(state)

    reply = llm.invoke(
        [
            SystemMessage(content=HTML_GENERATOR_SYSTEM + "\n\n" + HTML_FEW_SHOT),
            HumanMessage(content=brief),
        ]
    )

    html = _strip_md_fences(reply.content)
    html = _force_line_paths_fill_none(html)
    # Inject pre-built icon symbols right after <body> so the LLM's
    # <use href="#icon-X"> references resolve.
    icon_defs = get_icon_defs_html()
    if "<body>" in html:
        html = html.replace("<body>", "<body>\n" + icon_defs, 1)
    else:
        # Fallback: put them before #root if <body> tag was omitted.
        html = html.replace('<div id="root"', icon_defs + '\n<div id="root"', 1)
    (state.project_dir / "index.html").write_text(html, encoding="utf-8")

    usage = reply.usage_metadata or {}
    log.info(
        "html_generated",
        extra={
            "html_bytes": len(html),
            "in_tokens": usage.get("input_tokens", 0),
            "out_tokens": usage.get("output_tokens", 0),
        },
    )
    return {
        "html": html,
        "total_input_tokens": state.total_input_tokens + usage.get("input_tokens", 0),
        "total_output_tokens": state.total_output_tokens + usage.get("output_tokens", 0),
    }
