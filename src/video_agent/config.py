"""Central configuration. Every tunable knob lives here.

We use `python-dotenv` to load a `.env` file at import time, so any code that
imports `config` gets the API key on `os.environ` without extra setup.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Walks up from this file to find the nearest `.env`. If you start a server
# from a different cwd, this still works because we resolve relative to here.
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(_PROJECT_ROOT / ".env")

# ── LLM ──────────────────────────────────────────────────────────────────────
# Default: Gemini 2.5 Flash ($0.30 / $2.50 per MTok). Override via env to test
# other models (Gemini 3.5 Flash, Gemma 4 31B, Gemini 2.5 Pro, etc.).
MODEL = os.getenv("VIDEO_AGENT_MODEL", "gemini-2.5-flash")
PRICE_PER_MTOK_INPUT = float(os.getenv("VIDEO_AGENT_PRICE_IN", "0.30"))
PRICE_PER_MTOK_OUTPUT = float(os.getenv("VIDEO_AGENT_PRICE_OUT", "2.50"))

# Gemini Flash/Pro models bill internal "reasoning" tokens at the output rate.
# A high thinking_budget can balloon a single call to $0.50+ even when the
# visible reply is tiny. We cap it tight for cost control. Set -1 to disable
# the cap (let the model decide). 0 = no thinking; 2048 = light; 8192 = heavy.
THINKING_BUDGET = int(os.getenv("VIDEO_AGENT_THINKING_BUDGET", "2048"))

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# ── Budget / safety ──────────────────────────────────────────────────────────
# Hard ceiling per video. The agent aborts the next LLM call if we cross this.
MAX_USD_PER_VIDEO = float(os.getenv("VIDEO_AGENT_MAX_USD", "0.20"))
# How many times the agent is allowed to fix lint errors before giving up.
MAX_FIX_ROUNDS = int(os.getenv("VIDEO_AGENT_MAX_FIX_ROUNDS", "2"))

# ── Filesystem ───────────────────────────────────────────────────────────────
OUTPUT_DIR = Path(os.getenv("VIDEO_AGENT_OUT", _PROJECT_ROOT / "out")).resolve()
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Default video format. Vertical 1080x1920 = 9:16 for TikTok/Reels/Shorts.
DEFAULT_WIDTH = 1080
DEFAULT_HEIGHT = 1920
DEFAULT_DURATION_SEC = 60

# Chrome render workers. Default "auto" lets HyperFrames decide based on CPU.
# Set to 1 on memory-constrained hosts (e.g. Render free tier 512 MB).
RENDER_WORKERS: str = os.getenv("VIDEO_AGENT_RENDER_WORKERS", "auto")


def assert_ready() -> None:
    """Fail fast if env is missing. Called from CLI/server entrypoints."""
    if not GOOGLE_API_KEY:
        raise RuntimeError(
            "GOOGLE_API_KEY is not set. Copy .env.example to .env and fill it in."
        )
