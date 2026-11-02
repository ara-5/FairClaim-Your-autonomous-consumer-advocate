"""Demo server: python -m uvicorn fairclaim.server:app"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from .agent import FairClaimAgent
from .benchmark import report
from .brain import make_brain
from .cases import named_demos
from .sim import SimUser, World

app = FastAPI(title="FairClaim")
PAGE = (Path(__file__).parent / "ui.html").read_text(encoding="utf-8")


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return PAGE


@app.get("/api/scenarios")
def scenarios() -> list[dict]:
    return [{"id": k, "title": v[0]} for k, v in named_demos().items()]


@app.get("/api/run/{scenario_id}")
def run(scenario_id: str) -> dict:
    demos = named_demos()
    if scenario_id not in demos:
        raise HTTPException(404, "unknown scenario")
    title, sc = demos[scenario_id]
    agent = FairClaimAgent(make_brain())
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
