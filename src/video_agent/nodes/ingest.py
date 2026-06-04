"""Ingest node: copy user-provided audio + script into the project.

Runs after `scaffold`. After this, state has:
  audio_path     -> <project>/assets/audio.mp3
  total_duration -> ffprobe(audio.mp3)

The script is also persisted to <project>/script.txt for inspection / future
editing. No subtitles are required or used.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from video_agent.state import AgentState
from video_agent.tools import hyperframes as hf


def ingest_assets(state: AgentState) -> dict:
    assert state.project_dir is not None, "scaffold must run before ingest_assets"
    assert state.audio_input_path is not None, "audio_input_path is required"

    project: Path = state.project_dir
    assets = project / "assets"
    assets.mkdir(parents=True, exist_ok=True)

    audio_dst = assets / "audio.mp3"
    shutil.copyfile(state.audio_input_path, audio_dst)

    (project / "script.txt").write_text(state.script_text, encoding="utf-8")

    duration = hf._probe_duration(audio_dst)  # noqa: SLF001
    if duration <= 0.0:
        raise RuntimeError(f"ffprobe returned no duration for {audio_dst}")

    return {
        "audio_path": audio_dst,
        "total_duration": duration,
    }
