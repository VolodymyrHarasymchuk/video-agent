"""FastAPI wrapper.

Endpoints:
    POST /generate       multipart: script + audio file -> {job_id}
    POST /generate_json  JSON: script + audio_base64    -> {job_id}
    POST /edit           JSON: project_dir + instruction -> {job_id}
    GET  /jobs/{id}      poll a job
    GET  /files/...      static download of produced MP4s
    GET  /docs           Swagger UI

Run with: uvicorn video_agent.server:app --reload
"""

from __future__ import annotations

import base64
import logging
import shutil
import tempfile
import threading
import time
import traceback
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from video_agent import config
from video_agent.costs import tokens_to_usd
from video_agent.graph import build_edit_graph, build_generate_graph
from video_agent.logging_setup import setup_logging
from video_agent.tools import hyperframes as hf

setup_logging()
log = logging.getLogger("video_agent.server")


# ─────────────────────────────────────────────────────────────────────────────
# Response models  (request bodies use multipart `Form` / `File` parameters,
# so they don't need a Pydantic model)
# ─────────────────────────────────────────────────────────────────────────────


class EditRequest(BaseModel):
    project_dir: str
    instruction: str = Field(min_length=3)
    quality: str = "standard"


class GenerateJsonRequest(BaseModel):
    """Same shape as POST /generate but with audio inlined as base64.

    Use this from n8n when the HTTP Request node can't mix text + binary
    fields in one multipart body. n8n stores binary attachments as base64
    internally, so you can reference them with `{{ $binary.data.data }}` in
    the body field's value.
    """

    script: str = Field(min_length=3, description="The narration text.")
    audio_base64: str = Field(min_length=16, description="MP3 bytes encoded as base64 (no data: prefix).")
    quality: str = "standard"
    palette: Optional[str] = None
    name: Optional[str] = None


class JobAccepted(BaseModel):
    job_id: str
    status: str = "queued"


class JobStatus(BaseModel):
    job_id: str
    kind: str
    status: str
    created_at: str
    finished_at: str | None = None
    progress: list[str] = Field(default_factory=list)
    mp4_url: str | None = None
    cost_usd: float | None = None
    error: str | None = None


# ─────────────────────────────────────────────────────────────────────────────
# In-memory job store
# ─────────────────────────────────────────────────────────────────────────────


class JobStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._jobs: dict[str, dict[str, Any]] = {}

    def create(self, kind: str) -> str:
        job_id = uuid.uuid4().hex[:12]
        with self._lock:
            self._jobs[job_id] = {
                "job_id": job_id,
                "kind": kind,
                "status": "queued",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "finished_at": None,
                "progress": [],
                "mp4_url": None,
                "cost_usd": None,
                "error": None,
            }
        return job_id

    def update(self, job_id: str, **fields: Any) -> None:
        with self._lock:
            if job_id in self._jobs:
                self._jobs[job_id].update(fields)

    def append_progress(self, job_id: str, line: str) -> None:
        with self._lock:
            if job_id in self._jobs:
                self._jobs[job_id]["progress"].append(line)

    def get(self, job_id: str) -> dict[str, Any] | None:
        with self._lock:
            return dict(self._jobs[job_id]) if job_id in self._jobs else None


jobs = JobStore()


# ─────────────────────────────────────────────────────────────────────────────
# App
# ─────────────────────────────────────────────────────────────────────────────


app = FastAPI(
    title="Video Agent",
    description="HyperFrames video generator. Multipart-upload friendly for n8n.",
    version="0.2.0",
)


@app.on_event("startup")
def _startup() -> None:
    config.assert_ready()
    # Verify the HyperFrames CLI responds. Failing here is dramatically better
    # than failing two minutes into the first render.
    try:
        version = hf._run(["--version"]).strip()  # noqa: SLF001
    except Exception as exc:
        raise RuntimeError(
            "npx hyperframes is not responding. Run `npx hyperframes doctor` "
            "before starting the server."
        ) from exc
    log.info(
        "server_ready",
        extra={
            "model": config.MODEL,
            "hyperframes_version": version,
            "out_dir": str(config.OUTPUT_DIR),
            "max_usd": config.MAX_USD_PER_VIDEO,
            "thinking_budget": config.THINKING_BUDGET,
        },
    )


app.mount("/files", StaticFiles(directory=str(config.OUTPUT_DIR)), name="files")


@app.exception_handler(Exception)
async def _unhandled(request: Request, exc: Exception):
    log.exception("unhandled error on %s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={"error": {"type": exc.__class__.__name__, "message": str(exc)}},
    )


# ─────────────────────────────────────────────────────────────────────────────
# Background work
# ─────────────────────────────────────────────────────────────────────────────


def _stream_upload_to(upload: UploadFile, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("wb") as out:
        shutil.copyfileobj(upload.file, out)
    upload.file.close()


def _mp4_url(mp4_path: Path | str | None, base_url: str) -> str | None:
    if not mp4_path:
        return None
    p = Path(str(mp4_path)).resolve()
    try:
        rel = p.relative_to(config.OUTPUT_DIR)
    except ValueError:
        return None
    return f"{base_url.rstrip('/')}/files/{str(rel).replace(chr(92), '/')}"


def _run_graph_job(
    job_id: str,
    graph: Any,
    initial: dict,
    base_url: str,
    cleanup_dirs: list[Path] | None = None,
) -> None:
    start = time.perf_counter()
    jobs.update(job_id, status="running")
    try:
        final: dict = {}
        for step in graph.stream(initial, stream_mode="updates"):
            for node_name, update in step.items():
                jobs.append_progress(job_id, node_name)
                final.update(update)

        in_tok = final.get("total_input_tokens", 0)
        out_tok = final.get("total_output_tokens", 0)
        usd = tokens_to_usd(in_tok, out_tok)

        jobs.update(
            job_id,
            status="done",
            finished_at=datetime.now(timezone.utc).isoformat(),
            mp4_url=_mp4_url(final.get("mp4_path"), base_url),
            cost_usd=round(usd, 6),
        )
        log.info("job %s done in %.1fs cost=$%.4f", job_id, time.perf_counter() - start, usd)
    except Exception as exc:
        log.exception("job %s failed", job_id)
        jobs.update(
            job_id,
            status="failed",
            finished_at=datetime.now(timezone.utc).isoformat(),
            error=f"{exc.__class__.__name__}: {exc}",
        )
        jobs.append_progress(job_id, "ERROR\n" + traceback.format_exc()[-1000:])
    finally:
        for d in cleanup_dirs or []:
            shutil.rmtree(d, ignore_errors=True)


# ─────────────────────────────────────────────────────────────────────────────
# Endpoints
# ─────────────────────────────────────────────────────────────────────────────


@app.post("/generate", response_model=JobAccepted, status_code=202)
def generate(
    request: Request,
    background: BackgroundTasks,
    script: str = Form(..., min_length=3, description="The narration text."),
    audio: UploadFile = File(..., description="audio.mp3 from your TTS source"),
    quality: str = Form("standard", description="draft | standard | high"),
    palette: Optional[str] = Form(None),
    name: Optional[str] = Form(None, description="Slug hint; defaults to first words of script."),
) -> JobAccepted:
    """Start a generate job from a script + audio upload."""
    staging = Path(tempfile.mkdtemp(prefix="va-up-"))
    audio_staged = staging / "audio.mp3"
    _stream_upload_to(audio, audio_staged)

    job_id = jobs.create("generate")
    initial = {
        "user_prompt": "(uploaded)",
        "script_text": script,
        "audio_input_path": audio_staged,
        "palette_hint": palette,
        "name_hint": name,
        "render_quality": quality,
    }
    background.add_task(
        _run_graph_job, job_id, build_generate_graph(), initial,
        str(request.base_url), [staging],
    )
    return JobAccepted(job_id=job_id)


@app.post("/generate_json", response_model=JobAccepted, status_code=202)
def generate_json(
    req: GenerateJsonRequest,
    background: BackgroundTasks,
    request: Request,
) -> JobAccepted:
    """Same as /generate but takes audio inline as base64 in a JSON body.

    Useful when the caller (e.g. older n8n HTTP node) can't mix text + binary
    in one multipart request.
    """
    # Tolerate a `data:audio/mpeg;base64,` prefix if the caller sends one.
    raw = req.audio_base64
    if "," in raw and raw.lstrip().startswith("data:"):
        raw = raw.split(",", 1)[1]

    try:
        audio_bytes = base64.b64decode(raw, validate=True)
    except Exception as exc:
        raise HTTPException(400, f"audio_base64 is not valid base64: {exc}")
    if len(audio_bytes) < 1024:
        raise HTTPException(400, f"decoded audio is suspiciously small ({len(audio_bytes)} bytes)")

    staging = Path(tempfile.mkdtemp(prefix="va-up-"))
    audio_staged = staging / "audio.mp3"
    audio_staged.write_bytes(audio_bytes)

    job_id = jobs.create("generate")
    initial = {
        "user_prompt": "(uploaded)",
        "script_text": req.script,
        "audio_input_path": audio_staged,
        "palette_hint": req.palette,
        "name_hint": req.name,
        "render_quality": req.quality,
    }
    background.add_task(
        _run_graph_job, job_id, build_generate_graph(), initial,
        str(request.base_url), [staging],
    )
    return JobAccepted(job_id=job_id)


@app.post("/edit", response_model=JobAccepted, status_code=202)
def edit(req: EditRequest, background: BackgroundTasks, request: Request) -> JobAccepted:
    project_dir = Path(req.project_dir)
    if not project_dir.is_absolute():
        project_dir = (config.OUTPUT_DIR / project_dir).resolve()
    if not (project_dir / "index.html").exists():
        raise HTTPException(404, f"No index.html at {project_dir}")

    job_id = jobs.create("edit")
    initial = {
        "user_prompt": "(edit)",
        "project_dir": project_dir,
        "edit_instruction": req.instruction,
        "render_quality": req.quality,
    }
    background.add_task(
        _run_graph_job, job_id, build_edit_graph(), initial,
        str(request.base_url),
    )
    return JobAccepted(job_id=job_id)


@app.get("/jobs/{job_id}", response_model=JobStatus)
def get_job(job_id: str) -> JobStatus:
    data = jobs.get(job_id)
    if data is None:
        raise HTTPException(404, "unknown job_id")
    return JobStatus(**data)


@app.get("/healthz")
def healthz() -> dict:
    return {"ok": True, "model": config.MODEL}
