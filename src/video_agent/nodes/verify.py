"""Verify node: runs lint + inspect, distills findings to actionable errors.

We only treat `severity == "error"` items as blockers. Warnings get surfaced
to the fix prompt but don't trigger another round on their own.
"""

from __future__ import annotations

import logging
from typing import Any

from video_agent.state import AgentState
from video_agent.tools import hyperframes as hf

log = logging.getLogger(__name__)


def _collect_errors(findings: dict, key: str) -> list[dict]:
    """Pull error-severity entries from a CLI findings blob.

    `lint --json` uses `findings`; `inspect --json` uses `issues`. We
    normalize them to the same minimal shape so the fix prompt is short.
    """
    items: list[dict[str, Any]] = findings.get(key, []) or []
    out: list[dict] = []
    for it in items:
        if it.get("severity") != "error":
            continue
        out.append(
            {
                "source": key,  # "findings" or "issues"
                "code": it.get("code") or it.get("rule") or "",
                "selector": it.get("selector") or "",
                "text": (it.get("text") or "")[:80],
                "message": (it.get("message") or "")[:200],
            }
        )
    return out


def verify(state: AgentState) -> dict:
    assert state.project_dir is not None

    lint_res = hf.lint(state.project_dir)
    inspect_res = hf.inspect(state.project_dir)

    errors = _collect_errors(lint_res, "findings") + _collect_errors(
        inspect_res, "issues"
    )

    findings = {
        "lint_ok": bool(lint_res.get("ok")),
        "inspect_ok": bool(inspect_res.get("ok")),
        "error_count": len(errors),
        "errors": errors,
        "lint_warning_count": int(lint_res.get("warningCount", 0)),
        "inspect_warning_count": int(inspect_res.get("warningCount", 0)),
    }
    log.info(
        "verify_done",
        extra={
            "errors": findings["error_count"],
            "lint_warnings": findings["lint_warning_count"],
            "inspect_warnings": findings["inspect_warning_count"],
        },
    )
    return {"lint_findings": findings}
