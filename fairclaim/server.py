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
from .audit import AuditLog
from .models import PORTAL, Scenario
from .proactive import demo_feed, scan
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


PROACTIVE = {
    "proactive_return_window": ("Proactive: it spots a damaged delivery with 3 days left to return", "return_window"),
    "proactive_duplicate": ("Proactive: it spots a double charge, ignores a phishing email", "duplicate_charge"),
}


def _run_proactive(kind: str) -> tuple:
    """Watch the feed, suggest, let the simulated user accept the suggestion of this kind, then run the case."""
    txns, emails, today = demo_feed()
    audit = AuditLog()
    suggestion = next(s for s in scan(txns, emails, today, audit, {"emirates_id": "784-1990-1234567-1"}) if s.kind == kind)
    audit.add(today, "user_accepts", title=suggestion.title)
    sc = Scenario(suggestion.case, "stalling", frozenset(), PORTAL, True, frozenset())
    agent = FairClaimAgent(make_brain(), audit=audit)
    return sc, agent


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return PAGE


@app.get("/api/scenarios")
def scenarios() -> list[dict]:
    return [{"id": k, "title": v[0]} for k, v in {**named_demos(), **_extra_demos(), **PROACTIVE}.items()]


@app.get("/api/run/{scenario_id}")
def run(scenario_id: str) -> dict:
    demos = {k: (v[0], v[1], {}) for k, v in named_demos().items()} | _extra_demos()
    if scenario_id in PROACTIVE:
        title = PROACTIVE[scenario_id][0]
        sc, agent = _run_proactive(PROACTIVE[scenario_id][1])
    elif scenario_id in demos:
        title, sc, kwargs = demos[scenario_id]
        agent = FairClaimAgent(make_brain(), **kwargs)
    else:
        raise HTTPException(404, "unknown scenario")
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
