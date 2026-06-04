"""Scaffold node: create a fresh HyperFrames project directory.

Slug priority:
  1. state.name_hint (caller-provided)
  2. First 6 words of the script
  3. Fallback "video"
"""

from __future__ import annotations

from video_agent import config
from video_agent.state import AgentState
from video_agent.tools import hyperframes as hf


def _derive_slug(state: AgentState) -> str:
    if state.name_hint:
        return hf.slugify(state.name_hint)
    if state.script_text:
        snippet = " ".join(state.script_text.strip().split()[:6])
        return hf.slugify(snippet)
    return "video"


def scaffold(state: AgentState) -> dict:
    slug = _derive_slug(state) or "video"
    project = hf.init_project(slug, config.OUTPUT_DIR)
    return {"project_dir": project}
