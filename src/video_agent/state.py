"""Pydantic models shared across nodes.

Inputs (from n8n / external script + audio source):
  script.txt : the prose to narrate
  audio.mp3  : the recorded narration

No subtitles, no captions. The agent's job is purely visual: segment the
script into scenes and render motion-graphics-style HTML.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, model_validator


PaletteKey = Literal["midnight-orange"]


# Visual templates the planner picks from per-scene. Each maps to a concrete
# markup pattern documented in prompts.py / HTML_GENERATOR_SYSTEM.
SceneTemplate = Literal[
    "hook",           # opener: big headline + accent line + ghost word
    "data-card",      # mock data table (rows with colored numbers)
    "metric-grid",    # 2x3 grid of colored metric tiles
    "flow",           # vertical pipeline diagram with connector arrows
    "social-proof",   # stacked testimonial-style cards
    "benefit-pills",  # pill-shaped rows with colored bullet dots
    "cta",            # closer: button + tags + meta corners
    "free",           # creative composition: SVG illustration, custom chart,
                      # logo collage, diagram, comparison, whatever fits.
                      # Use this when no other template suits the content.
]


class Scene(BaseModel):
    """One scene of the final video. ~5-12 seconds."""

    id: str = Field(description="Stable slug like 's1-hook'. lowercase, dashes.")
    start: float = Field(ge=0, description="Seconds from video start.")
    duration: float = Field(gt=2.0, le=15.0, description="Seconds.")

    template: SceneTemplate = Field(
        description="Visual layout pattern for this scene. See SceneTemplate."
    )
    label: str = Field(min_length=1, max_length=40)
    title: str = Field(min_length=3, max_length=120)
    accent: str | None = Field(default=None, max_length=60)
    subtitle: str = Field(min_length=3, max_length=140)
    quote: str = Field(
        min_length=5,
        description="Exact slice of the provided script that this scene covers.",
    )


class ScenePlan(BaseModel):
    theme: str
    palette: PaletteKey
    total_duration: float = Field(gt=2.0, le=300.0)
    scenes: list[Scene] = Field(min_length=3, max_length=8)

    @model_validator(mode="after")
    def _check_timing(self) -> "ScenePlan":
        running = 0.0
        for i, scene in enumerate(self.scenes):
            if abs(scene.start - running) > 0.05:
                raise ValueError(
                    f"scene[{i}] start={scene.start} but previous ended at {running:.2f}"
                )
            running += scene.duration
        if abs(running - self.total_duration) > 0.5:
            raise ValueError(
                f"sum(scene durations)={running:.2f} != total_duration={self.total_duration:.2f}"
            )
        return self


class AgentState(BaseModel):
    # Legacy field kept for back-compat with edit-graph callers.
    user_prompt: str = ""

    # Inputs
    script_text: str = ""
    audio_input_path: Path | None = None

    # Optional context
    palette_hint: PaletteKey | None = None
    name_hint: str | None = None

    # Edit-mode only
    edit_instruction: str | None = None

    # Filled in by ingest_assets
    project_dir: Path | None = None
    audio_path: Path | None = None
    total_duration: float | None = None

    # Filled in by plan_scenes
    plan: ScenePlan | None = None

    # Filled in by generate_html / fix
    html: str | None = None
    lint_findings: dict | None = None
    fix_rounds: int = 0

    # Render settings
    render_quality: str = "standard"
    render_fps: int = 30

    mp4_path: Path | None = None

    total_input_tokens: int = 0
    total_output_tokens: int = 0
