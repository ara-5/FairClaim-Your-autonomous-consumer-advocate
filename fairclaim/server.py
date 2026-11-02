"""Demo server: python -m uvicorn fairclaim.server:app"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from .agent import FairClaimAgent
from .benchmark import report
from .brain import make_brain
from .cases import WORLDS, build, named_demos
from .preferences import Memory, UserPrefs
from .sim import SimUser, World

app = FastAPI(title="FairClaim")
PAGE = (Path(__file__).parent / "ui.html").read_text(encoding="utf-8")


def _extra_demos() -> dict:
    """Scenarios that show standing preferences and memory. Each returns (title, scenario, agent kwargs)."""
    liar = build("ORD-55001", WORLDS[0], "liar", True, True, False, False, frozenset(), 1299.0)
    memory = Memory()
    memory.record(liar.case.merchant, "resolved", True, 16)
    return {
        "remembers_seller": ("It remembers this seller stalled you before, so it escalates sooner", liar, {"memory": memory}),
        "partial_by_preference": ("Seller offers 50%: your standing preference says accept 50% or more",
                                  build("ORD-55002", WORLDS[0], "partial", True, True, False, False, frozenset(), 1000.0),
                                  {"prefs": UserPrefs(min_partial_pct=50, tone="friendly")}),
    }


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return PAGE


@app.get("/api/scenarios")
def scenarios() -> list[dict]:
    return [{"id": k, "title": v[0]} for k, v in {**named_demos(), **_extra_demos()}.items()]


@app.get("/api/run/{scenario_id}")
def run(scenario_id: str) -> dict:
    demos = {k: (v[0], v[1], {}) for k, v in named_demos().items()} | _extra_demos()
    if scenario_id not in demos:
        raise HTTPException(404, "unknown scenario")
    title, sc, kwargs = demos[scenario_id]
    agent = FairClaimAgent(make_brain(), **kwargs)
    result = agent.run(sc, World(sc), SimUser(sc))
    return {
        "title": title,
        "goal": sc.case.goal,
        "merchant": sc.case.merchant,
        "amount": sc.case.amount,
        "events": [{"day": e["day"], "event": e["event"], "data": e["data"], "hash": e["hash"][:10]} for e in agent.audit.entries],
        "outcome": result.outcome,
        "days": result.days,
        "interventions": result.interventions,
        "chain_valid": agent.audit.verify(),
    }


@app.get("/api/bench")
def bench() -> dict:
    return {"text": report(60)}
