"""LangGraph wiring.

Generate graph:
    START -> scaffold -> ingest_assets -> plan_scenes -> generate_html -> verify
                                                                            │
                                                                  ┌─────────┼─────────┐
                                                                  ▼                   ▼
                                                              fix_html → verify   render → END
                                                              (loops back)

Edit graph:
    START -> load_project -> patch_html -> verify -> (errors?) -> fix_html -> verify
                                                                  ↘ no errors ↘
                                                                          render -> END
"""

from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from video_agent import config
from video_agent.nodes.fix import fix_html
from video_agent.nodes.html import generate_html
from video_agent.nodes.ingest import ingest_assets
from video_agent.nodes.load import load_project
from video_agent.nodes.patch import patch_html
from video_agent.nodes.plan import plan_scenes
from video_agent.nodes.render import render
from video_agent.nodes.scaffold import scaffold
from video_agent.nodes.verify import verify
from video_agent.state import AgentState


def _route_after_verify(state: AgentState) -> str:
    findings = state.lint_findings or {}
    errors = int(findings.get("error_count", 0))
    if errors > 0 and state.fix_rounds < config.MAX_FIX_ROUNDS:
        return "fix_html"
    return "render"


def build_generate_graph():
    g = StateGraph(AgentState)

    g.add_node("scaffold", scaffold)
    g.add_node("ingest_assets", ingest_assets)
    g.add_node("plan_scenes", plan_scenes)
    g.add_node("generate_html", generate_html)
    g.add_node("verify", verify)
    g.add_node("fix_html", fix_html)
    g.add_node("render", render)

    g.add_edge(START, "scaffold")
    g.add_edge("scaffold", "ingest_assets")
    g.add_edge("ingest_assets", "plan_scenes")
    g.add_edge("plan_scenes", "generate_html")
    g.add_edge("generate_html", "verify")

    g.add_conditional_edges(
        "verify",
        _route_after_verify,
        {"fix_html": "fix_html", "render": "render"},
    )
    g.add_edge("fix_html", "verify")
    g.add_edge("render", END)

    return g.compile()


def build_edit_graph():
    g = StateGraph(AgentState)

    g.add_node("load_project", load_project)
    g.add_node("patch_html", patch_html)
    g.add_node("verify", verify)
    g.add_node("fix_html", fix_html)
    g.add_node("render", render)

    g.add_edge(START, "load_project")
    g.add_edge("load_project", "patch_html")
    g.add_edge("patch_html", "verify")

    g.add_conditional_edges(
        "verify",
        _route_after_verify,
        {"fix_html": "fix_html", "render": "render"},
    )
    g.add_edge("fix_html", "verify")
    g.add_edge("render", END)

    return g.compile()
