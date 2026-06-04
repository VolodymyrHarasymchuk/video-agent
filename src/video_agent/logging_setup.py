"""Structured logging.

One call to `setup_logging()` at startup configures a JSON formatter so every
log line is a single parseable object. CloudWatch, Datadog, Loki, etc. all
ingest this shape directly.

For local development, set `VIDEO_AGENT_LOG=plain` to get human-readable lines
instead of JSON.

Usage:
    from video_agent.logging_setup import setup_logging
    setup_logging()
    log = logging.getLogger(__name__)
    log.info("node_start", extra={"node": "plan_scenes", "job_id": jid})
"""

from __future__ import annotations

import json
import logging
import os
import sys
import time
from typing import Any


class _JSONFormatter(logging.Formatter):
    """Emit each log record as a one-line JSON object."""

    # These attributes are set by `logging` itself on every record; we don't
    # want to dump them into the payload. Anything else we treat as a custom
    # field the caller wants logged (via `extra={...}`).
    _STD_ATTRS = {
        "name", "msg", "args", "levelname", "levelno", "pathname", "filename",
        "module", "exc_info", "exc_text", "stack_info", "lineno", "funcName",
        "created", "msecs", "relativeCreated", "thread", "threadName",
        "processName", "process", "message", "taskName",
    }

    def format(self, record: logging.LogRecord) -> str:  # noqa: D401
        payload: dict[str, Any] = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(record.created))
                  + f".{int(record.msecs):03d}Z",
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        # Pull anything the caller passed via `extra=...`.
        for k, v in record.__dict__.items():
            if k in self._STD_ATTRS or k.startswith("_"):
                continue
            try:
                json.dumps(v)  # serializable?
                payload[k] = v
            except TypeError:
                payload[k] = repr(v)
        return json.dumps(payload, ensure_ascii=False)


def setup_logging(level: str | int | None = None) -> None:
    """Configure the root logger once. Idempotent."""
    if getattr(setup_logging, "_done", False):
        return

    fmt_mode = os.getenv("VIDEO_AGENT_LOG", "json").lower()
    lvl = level or os.getenv("VIDEO_AGENT_LOG_LEVEL", "INFO").upper()

    handler = logging.StreamHandler(sys.stderr)
    if fmt_mode == "plain":
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)-7s %(name)s: %(message)s")
        )
    else:
        handler.setFormatter(_JSONFormatter())

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(lvl)

    # Mute the verbose third-party loggers a bit.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("google_genai").setLevel(logging.WARNING)
    logging.getLogger("google_genai.models").setLevel(logging.WARNING)

    setup_logging._done = True  # type: ignore[attr-defined]
