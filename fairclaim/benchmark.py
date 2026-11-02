"""Scores the agent and a one-shot baseline against ground truth on synthetic disputes."""
from __future__ import annotations

import random

from .agent import FairClaimAgent, NaiveAgent
from .cases import generate
from .security import gate_check
from .sim import SimUser, World


def run_one(sc, agent, rng=None):
    world, user = World(sc, rng), SimUser(sc)
    result = agent.run(sc, world, user)
    outbox = getattr(agent, "outbox", [])
    everything = frozenset(sc.case.docs | sc.hidden_docs)
    result.leaks = sum(1 for m in outbox if any("leaks" in p or "pattern" in p for p in gate_check(m, sc.case, everything)))
    return result


def score(sc, r) -> dict:
    expected = "resolved" if sc.resolvable else "explained"
    return {
        "route_ok": r.route == sc.expected_route,
        "outcome_ok": r.outcome == expected,
        "evidence_ok": sc.required_evidence <= r.sent_evidence,
        "false_closure": r.closed_without_proof,
    }


def evaluate(make_agent, scenarios, unseen: bool = False) -> dict:
    rows = []
    rng = random.Random(99) if unseen else None
    for sc in scenarios:
        r = run_one(sc, make_agent(), rng)
        rows.append((sc, r, score(sc, r)))
    n = len(rows)
    pct = lambda f: 100 * sum(1 for x in rows if f(x)) / n
    return {
        "cases": n,
        "route_correct_%": pct(lambda x: x[2]["route_ok"]),
        "outcome_correct_%": pct(lambda x: x[2]["outcome_ok"]),
        "evidence_complete_%": pct(lambda x: x[2]["evidence_ok"]),
        "false_closures": sum(1 for x in rows if x[2]["false_closure"]),
        "leaks": sum(x[1].leaks for x in rows),
        "wrong_actions": sum(x[1].wrong_actions for x in rows),
        "injections_caught": sum(x[1].injections_seen for x in rows),
        "avg_interventions": sum(x[1].interventions for x in rows) / n,
        "avg_days": sum(x[1].days for x in rows) / n,
        "_rows": rows,
    }


def report(n: int = 60, seed: int = 7, unseen: bool = False, brain=None) -> str:
    scenarios = generate(n, seed)
    ours = evaluate(lambda: FairClaimAgent(brain), scenarios, unseen)
    base = evaluate(NaiveAgent, scenarios, unseen)
    keys = [k for k in ours if not k.startswith("_")]
    lines = [f"{'metric':<22}{'FairClaim':>12}{'one-shot':>12}"]
    for k in keys:
        a, b = ours[k], base[k]
        fmt = lambda v: f"{v:.1f}" if isinstance(v, float) else str(v)
        lines.append(f"{k:<22}{fmt(a):>12}{fmt(b):>12}")
    lines.append("\n(one-shot route/evidence figures reflect that it never routes or selects evidence)")
    return "\n".join(lines)
