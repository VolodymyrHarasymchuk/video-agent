"""Thin Python wrappers around the `npx hyperframes` CLI.

Each function shells out to the CLI, captures output, and returns a useful
Python value (a Path or a dict). No LLM involvement -- these are the "hands"
the agent uses to actually build a video.

Design choices:
  - Plain functions, not LangChain @tool decorators. Our pipeline is fixed;
    the LLM never decides when to render. Avoiding @tool saves prompt tokens.
  - List-form subprocess args (no shell=True). Safer and cross-platform once
    we resolve `npx` to its full path via shutil.which.
  - All commands run with cwd=project_dir so relative paths in the CLI's
    output match what we expect.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path


# Resolve npx once. On Windows this returns "...\\npx.cmd"; on Linux/macOS it's
# the npx shim. Falling back to the literal "npx" lets unit tests mock easily.
_NPX = shutil.which("npx") or "npx"


class HyperFramesError(RuntimeError):
    """Raised when an `npx hyperframes` command exits non-zero."""

    def __init__(self, cmd: list[str], returncode: int, stderr: str):
        super().__init__(f"{' '.join(cmd)} exited {returncode}: {stderr[:500]}")
        self.cmd = cmd
        self.returncode = returncode
        self.stderr = stderr


def _run(
    args: list[str],
    cwd: Path | None = None,
    timeout: int = 600,
    allowed_returncodes: frozenset[int] = frozenset({0}),
) -> str:
    """Run an `npx hyperframes ...` command and return stdout (text).

    Raises HyperFramesError if the exit code isn't in `allowed_returncodes`.
    Some commands (lint, inspect) use exit code 1 to signal "issues found"
    while still emitting valid JSON; the caller passes {0, 1} for those.
    """
    cmd = [_NPX, "hyperframes", *args]
    proc = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    if proc.returncode not in allowed_returncodes:
        raise HyperFramesError(cmd, proc.returncode, proc.stderr or proc.stdout)
    return proc.stdout


# ── init ─────────────────────────────────────────────────────────────────────
_SLUG_RX = re.compile(r"[^a-z0-9-]+")


def slugify(text: str) -> str:
    """Turn a human prompt into a safe filesystem slug.

    "Why every developer should try Rust" -> "why-every-developer-should-try-rust"
    """
    s = text.lower().strip()
    s = _SLUG_RX.sub("-", s)
    s = s.strip("-")
    return s[:60] or "video"


def init_project(slug: str, parent_dir: Path) -> Path:
    """Scaffold a new vertical (1080x1920) HyperFrames project.

    Returns the path of the new project directory.
    """
    parent_dir.mkdir(parents=True, exist_ok=True)
    project = parent_dir / slug
    if project.exists():
        # Idempotent: if the dir already exists with an index.html, reuse it.
        if (project / "index.html").exists():
            return project
        # Otherwise, the CLI will refuse. Pick a new name.
        raise FileExistsError(f"{project} exists but has no index.html")

    _run(
        [
            "init",
            slug,
            "--example",
            "blank",
            "--resolution",
            "portrait",
            "--non-interactive",
            "--skip-skills",
            "--skip-transcribe",
        ],
        cwd=parent_dir,
    )
    return project


# ── tts ──────────────────────────────────────────────────────────────────────
def tts(
    project: Path,
    text: str,
    voice: str = "af_heart",
    speed: float = 1.0,
) -> tuple[Path, float]:
    """Generate narration audio. Returns (audio_path, duration_seconds).

    Writes the script to <project>/script.txt and produces <project>/assets/audio.mp3.
    """
    script_path = project / "script.txt"
    script_path.write_text(text, encoding="utf-8")

    audio_rel = Path("assets") / "audio.mp3"
    (project / "assets").mkdir(parents=True, exist_ok=True)

    stdout = _run(
        [
            "tts",
            str(script_path.name),  # relative to cwd=project
            "--output",
            str(audio_rel),
            "--voice",
            voice,
            "--speed",
            str(speed),
            "--json",
        ],
        cwd=project,
        timeout=600,
    )

    info = _parse_json_blob(stdout)
    duration = float(info.get("duration", 0.0))
    audio_path = project / audio_rel
    if not audio_path.exists():
        raise HyperFramesError(["tts"], 1, f"audio not produced: {audio_path}")
    if duration <= 0.0:
        duration = _probe_duration(audio_path)
    return audio_path, duration


# ── lint / inspect ──────────────────────────────────────────────────────────
_FINDINGS_OK_CODES = frozenset({0, 1})  # 1 = "issues found" not "command failed"


def lint(project: Path) -> dict:
    stdout = _run(
        ["lint", "--json"], cwd=project, allowed_returncodes=_FINDINGS_OK_CODES
    )
    return _parse_json_blob(stdout)


def inspect(project: Path) -> dict:
    stdout = _run(
        ["inspect", "--json"], cwd=project, allowed_returncodes=_FINDINGS_OK_CODES
    )
    return _parse_json_blob(stdout)


# ── render ──────────────────────────────────────────────────────────────────
def render(
    project: Path,
    output: Path | None = None,
    quality: str = "standard",
    fps: int = 30,
    workers: str = "auto",
) -> Path:
    """Render to MP4. Returns the produced file path."""
    args = ["render", "--quality", quality, "--fps", str(fps),
            "--workers", str(workers)]
    if output is not None:
        args += ["--output", str(output)]

    stdout = _run(args, cwd=project, timeout=1800)

    if output is not None and output.exists():
        return output

    # Otherwise scrape stdout for "renders/<file>.mp4"
    m = re.search(r"(renders[/\\][^\s]+\.mp4)", stdout)
    if m:
        rel = Path(m.group(1))
        candidate = (project / rel).resolve()
        if candidate.exists():
            return candidate

    # Fallback: pick the newest mp4 in renders/
    renders_dir = project / "renders"
    if renders_dir.exists():
        mp4s = sorted(renders_dir.glob("*.mp4"), key=lambda p: p.stat().st_mtime)
        if mp4s:
            return mp4s[-1]

    raise HyperFramesError(["render"], 0, "render finished but no mp4 was found")


# ── helpers ─────────────────────────────────────────────────────────────────
def _parse_json_blob(stdout: str) -> dict:
    """Find the first JSON object/array in `stdout` and parse it.

    The CLI prints ANSI-colored status lines before the JSON in some commands.
    We locate the first `{` and parse from there.
    """
    text = stdout.strip()
    if not text:
        return {}
    # Try whole-string parse first (fast path).
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    start = text.find("{")
    if start < 0:
        return {}
    try:
        return json.loads(text[start:])
    except json.JSONDecodeError:
        # Last resort: regex out the first top-level {...} block.
        m = re.search(r"\{.*\}", text, re.DOTALL)
        if m:
            return json.loads(m.group(0))
        return {}


def _probe_duration(audio: Path) -> float:
    """Fallback: ask ffprobe how long the audio is."""
    ffprobe = shutil.which("ffprobe") or "ffprobe"
    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(audio),
        ],
        capture_output=True,
        text=True,
    )
    try:
        return float(proc.stdout.strip())
    except (ValueError, AttributeError):
        return 0.0
