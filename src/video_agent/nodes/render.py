"""Render node: produce the final MP4."""

from __future__ import annotations

import logging
import time

from video_agent import config
from video_agent.state import AgentState
from video_agent.tools import hyperframes as hf

log = logging.getLogger(__name__)


def render(state: AgentState) -> dict:
    assert state.project_dir is not None
    t0 = time.perf_counter()
    log.info(
        "render_start",
        extra={"quality": state.render_quality, "fps": state.render_fps},
    )
    mp4 = hf.render(
        project=state.project_dir,
        quality=state.render_quality,
        fps=state.render_fps,
        workers=config.RENDER_WORKERS,
    )
    log.info(
        "render_done",
        extra={
            "mp4_path": str(mp4),
            "bytes": mp4.stat().st_size if mp4.exists() else 0,
            "elapsed_s": round(time.perf_counter() - t0, 1),
        },
    )
    return {"mp4_path": mp4}
