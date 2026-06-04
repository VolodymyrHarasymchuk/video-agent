"""Load node: read an existing project's index.html into state.

Used by the edit graph. Pure file I/O.
"""

from __future__ import annotations

from video_agent.state import AgentState
from video_agent.tools import hyperframes as hf


def load_project(state: AgentState) -> dict:
    assert state.project_dir is not None, "edit graph requires project_dir on input"

    html_path = state.project_dir / "index.html"
    if not html_path.exists():
        raise FileNotFoundError(f"No index.html at {html_path}")
    html = html_path.read_text(encoding="utf-8")

    update: dict = {"html": html}

    audio_path = state.project_dir / "assets" / "audio.mp3"
    if audio_path.exists():
        update["audio_path"] = audio_path
        update["total_duration"] = hf._probe_duration(audio_path)  # noqa: SLF001

    return update
