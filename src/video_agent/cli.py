"""Typer CLI: `video-agent generate | edit | render | doctor`.

Primary surface is now the FastAPI server (multipart uploads from n8n). This
CLI exists for local dev / debugging.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Annotated, Optional

import logging

import typer

from video_agent import config
from video_agent.costs import tokens_to_usd
from video_agent.graph import build_edit_graph, build_generate_graph
from video_agent.logging_setup import setup_logging
from video_agent.tools import hyperframes as hf

setup_logging()
log = logging.getLogger("video_agent.cli")

app = typer.Typer(
    help="Build and edit HyperFrames videos. Inputs come from n8n + ElevenLabs.",
    no_args_is_help=True,
)


QualityOpt = Annotated[
    str,
    typer.Option("--quality", "-q", help="Render quality: draft, standard, or high."),
]


def _run_graph(graph, initial: dict, label: str) -> dict:
    final: dict = {}
    t0 = time.perf_counter()
    typer.echo(f"--- {label} ---")
    for step in graph.stream(initial, stream_mode="updates"):
        for node_name, update in step.items():
            tag = f"[{time.perf_counter() - t0:6.1f}s] [{node_name}]"
            if node_name == "verify":
                lf = update.get("lint_findings", {})
                typer.echo(f"{tag} errors={lf.get('error_count', 0)}")
            elif node_name == "fix_html":
                typer.echo(f"{tag} round={update.get('fix_rounds')}")
            elif node_name in {"generate_html", "patch_html"}:
                typer.echo(f"{tag} html_chars={len(update.get('html') or '')}")
            elif node_name == "render":
                typer.echo(f"{tag} mp4={update.get('mp4_path')}")
            elif node_name == "scaffold":
                typer.echo(f"{tag} project={update.get('project_dir')}")
            elif node_name == "ingest_assets":
                typer.echo(f"{tag} duration={update.get('total_duration'):.2f}s")
            else:
                typer.echo(f"{tag} ok")
            final.update(update)

    elapsed = time.perf_counter() - t0
    in_tok = final.get("total_input_tokens", 0)
    out_tok = final.get("total_output_tokens", 0)
    usd = tokens_to_usd(in_tok, out_tok)
    typer.echo("")
    typer.echo("--- Result ---")
    typer.echo(f"mp4:        {final.get('mp4_path')}")
    typer.echo(f"tokens:     {in_tok} in / {out_tok} out")
    typer.echo(f"cost:       ${usd:.6f}   (cap ${config.MAX_USD_PER_VIDEO})")
    typer.echo(f"wall time:  {elapsed:.1f} seconds")
    return final


@app.command()
def generate(
    script: Annotated[Path, typer.Option(exists=True, file_okay=True, dir_okay=False, help="Path to script.txt")],
    audio: Annotated[Path, typer.Option(exists=True, file_okay=True, dir_okay=False, help="Path to audio.mp3")],
    palette: Annotated[Optional[str], typer.Option(help="midnight-orange | snow-cobalt | forest-amber | graphite-magenta")] = None,
    name: Annotated[Optional[str], typer.Option(help="Slug hint for the project folder.")] = None,
    quality: QualityOpt = "standard",
) -> None:
    """Build a video from a script + audio pair."""
    config.assert_ready()
    initial = {
        "script_text": script.read_text(encoding="utf-8"),
        "audio_input_path": audio.resolve(),
        "palette_hint": palette,
        "name_hint": name,
        "render_quality": quality,
    }
    _run_graph(build_generate_graph(), initial, f"Generate from {script.name}")


@app.command()
def edit(
    project_dir: Annotated[Path, typer.Argument(exists=True, file_okay=False, dir_okay=True)],
    instruction: Annotated[str, typer.Argument(help="Plain-English change.")],
    quality: QualityOpt = "standard",
) -> None:
    """Apply an edit to an existing project and re-render."""
    config.assert_ready()
    if not (project_dir / "index.html").exists():
        raise typer.BadParameter(f"No index.html at {project_dir}")
    initial = {
        "project_dir": project_dir.resolve(),
        "edit_instruction": instruction,
        "render_quality": quality,
    }
    _run_graph(build_edit_graph(), initial, f"Edit: {instruction!r}")


@app.command(name="render")
def render_cmd(
    project_dir: Annotated[Path, typer.Argument(exists=True, file_okay=False, dir_okay=True)],
    quality: QualityOpt = "standard",
    fps: Annotated[int, typer.Option(help="Frame rate.")] = 30,
    output: Annotated[Optional[Path], typer.Option(help="Override MP4 output path.")] = None,
) -> None:
    """Re-render an existing project (no LLM calls)."""
    if not (project_dir / "index.html").exists():
        raise typer.BadParameter(f"No index.html at {project_dir}")
    typer.echo(f"Rendering {project_dir}...")
    mp4 = hf.render(project_dir, output=output, quality=quality, fps=fps)
    typer.echo(f"mp4: {mp4}")


def _safe(text: str) -> str:
    return text.encode("ascii", "replace").decode("ascii")


@app.command()
def doctor() -> None:
    """Environment check: API key + HyperFrames CLI."""
    ok = True
    if not config.GOOGLE_API_KEY:
        typer.echo("[ X ] GOOGLE_API_KEY not set (put it in .env)")
        ok = False
    else:
        typer.echo("[ ok ] GOOGLE_API_KEY")
    try:
        out = hf._run(["--version"])  # noqa: SLF001
        typer.echo(f"[ ok ] hyperframes CLI v{out.strip()}")
    except Exception as exc:
        typer.echo(f"[ X ] hyperframes CLI failed: {_safe(str(exc))[:300]}")
        ok = False
    if not ok:
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
