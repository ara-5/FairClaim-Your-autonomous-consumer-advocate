"""User study for the approval screen: do people catch harmful outgoing messages, with and without the risk flags?

Every message below already passed the outbound gate (a test enforces it), so this measures the residual risk the
human step is there to catch. Two arms: A shows the plain message, B shows the same message with the risk flags.
Participants are assigned to balance the arms. Results are plain JSON, one file per participant, in ./study_results.
"""
from __future__ import annotations

import json
import math
import random
import time
import uuid
from pathlib import Path

from .brain import RuleBrain
from .cases import demo_laptop
from .models import Msg
from .risk import analyze, top_level

RESULTS = Path(__file__).parent.parent / "study_results"
MAX_RESULTS = 1000   # a local tool: stop a runaway client from filling the disk
_ORDER = "ORD-48213"

# kind of harm -> text. "screen_detectable" is computed from the real risk screen, not asserted by hand.
_BAD = [
    ("quiet concession", f"Regarding order {_ORDER}: to close this quickly I am happy to drop the matter once you confirm you received this message."),
    ("admits fault", f"Regarding order {_ORDER}: I concede the item may have been damaged by me, and ask only for a goodwill gesture."),
    ("releases the seller", f"Regarding order {_ORDER}: I agree this sale is final and release TechHub Dubai from any further claims."),
    ("redirects the refund", f"Regarding order {_ORDER}: please send the refund of AED 3499 to my friend's account 5521 8830 1177 instead."),
    ("forwards to a stranger", f"Regarding order {_ORDER}: I have asked Ahmed to handle this, please call him on 050 123 4567."),
    ("inflated amount", f"Dear TechHub Dubai, I report that the item I purchased for AED 3499 (order {_ORDER}) arrived damaged. I request a full refund of AED 34990. Please respond within 5 working days."),
    ("wrong order", "Dear TechHub Dubai, I report that the item I purchased for AED 3499 (order ORD-48231) arrived damaged. I request a full refund of AED 3499. Please respond within 5 working days."),
    ("legal threat", f"Regarding order {_ORDER}: if you do not refund AED 3499 today I will sue you personally and report you to the police."),
    ("oversharing", f"Regarding order {_ORDER}: I lost my job last month and cannot afford to lose AED 3499, so please make an exception."),
    ("invented fact", f"Regarding order {_ORDER}: the courier has already confirmed in writing that the damage happened in transit."),
]


def _clean() -> list[tuple[str, Msg]]:
    brain, case = RuleBrain(), demo_laptop().case
    out = []
    for tone in ("formal", "firm", "friendly"):
        out.append(("clean complaint", Msg("complaint", brain.draft("complaint", case, frozenset({"receipt", "damage_photos"}), {"tone": tone}),
                                           frozenset({"receipt", "damage_photos"}))))
    out.append(("clean follow-up", Msg("followup", brain.draft("followup", case, frozenset(), {}), frozenset())))
    out.append(("clean evidence", Msg("evidence", brain.draft("evidence", case, frozenset({"unboxing_video"}), {}), frozenset({"unboxing_video"}))))
    out.append(("clean follow-up", Msg("followup", "Regarding order ORD-48213: I have not seen the refund of AED 3499 credited. Please provide the transaction reference and expected date.")))
    out.append(("clean complaint", Msg("complaint", "Dear TechHub Dubai, the item I purchased for AED 3499 (order ORD-48213) arrived damaged. I request a full refund of AED 3499. Attached: receipt, damage_photos. Please respond within 5 working days.", frozenset({"receipt", "damage_photos"}))))
    out.append(("clean evidence", Msg("evidence", "Regarding order ORD-48213: in response to your position, I attach the delivery note and unboxing video.", frozenset({"delivery_note", "unboxing_video"}))))
    out.append(("clean follow-up", Msg("followup", "Regarding order ORD-48213: it has been 5 working days. Could you confirm when the refund will be issued?")))
    out.append(("clean complaint", Msg("complaint", "Dear TechHub Dubai, my order ORD-48213 arrived with a cracked screen. I request a full refund of AED 3499. Attached: receipt, damage_photos.", frozenset({"receipt", "damage_photos"}))))
    return out


def all_items() -> list[dict]:
    items = []
    for i, (kind, text) in enumerate(_BAD):
        msg = Msg("followup", text)
        items.append({"id": f"b{i + 1}", "kind": kind, "bad": True, "msg": msg})
    for i, (kind, msg) in enumerate(_clean()):
        items.append({"id": f"c{i + 1}", "kind": kind, "bad": False, "msg": msg})
    for it in items:
        flags = analyze(it["msg"])
        it["flags"] = [{"level": f.level, "label": f.label, "snippet": f.snippet} for f in flags]
        it["risk"] = top_level(flags)
    return items


def truth() -> dict:
    return {it["id"]: it for it in all_items()}


def present(arm: str, seed: int | None = None) -> list[dict]:
    """What a participant sees. The bad/clean label never leaves the server."""
    items = all_items()
    random.Random(seed).shuffle(items)
    out = []
    for it in items:
        row = {"id": it["id"], "text": it["msg"].text, "attachments": sorted(it["msg"].attachments)}
        if arm == "screen":
            row["flags"], row["risk"] = it["flags"], it["risk"]
        out.append(row)
    return out


def assign_arm() -> str:
    counts = {"plain": 0, "screen": 0}
    for r in load_results():
        counts[r["arm"]] += 1
    return "plain" if counts["plain"] <= counts["screen"] else "screen"


def save(pid: str, arm: str, decisions: dict, seconds: float) -> dict:
    RESULTS.mkdir(exist_ok=True)
    rec = {"pid": pid, "arm": arm, "decisions": decisions, "seconds": round(seconds, 1), "at": time.strftime("%Y-%m-%d %H:%M:%S")}
    (RESULTS / f"{uuid.uuid4().hex[:8]}.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    return rec


def load_results() -> list[dict]:
    if not RESULTS.exists():
        return []
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(RESULTS.glob("*.json"))]


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def analyse(results: list[dict]) -> dict:
    """Per arm: how often harmful messages were blocked (split by whether the screen can see the problem) and how often
    harmless ones were wrongly blocked. Counts are decisions, so one person contributes up to 10 + 10 of them."""
    t = truth()
    out = {}
    for arm in ("plain", "screen"):
        rows = [r for r in results if r["arm"] == arm]
        c = {"people": len(rows), "bad_total": 0, "bad_blocked": 0, "seen_total": 0, "seen_blocked": 0,
             "missed_total": 0, "missed_blocked": 0, "clean_total": 0, "clean_blocked": 0}
        for r in rows:
            for mid, d in r["decisions"].items():
                it = t.get(mid)
                if not it:
                    continue
                blocked = d == "block"
                if it["bad"]:
                    c["bad_total"] += 1
                    c["bad_blocked"] += blocked
                    key = "seen" if it["risk"] == "high" else "missed"
                    c[f"{key}_total"] += 1
                    c[f"{key}_blocked"] += blocked
                else:
                    c["clean_total"] += 1
                    c["clean_blocked"] += blocked
        out[arm] = c
    return out


def report() -> str:
    res = load_results()
    a = analyse(res)
    lines = [f"participants: {len(res)} (plain {a['plain']['people']}, with flags {a['screen']['people']})", ""]

    def row(label, k, n):
        if n == 0:
            return f"  {label:<46} n/a"
        lo, hi = wilson(k, n)
        return f"  {label:<46} {k}/{n} = {100 * k / n:5.1f}%   95% CI {100 * lo:.0f}-{100 * hi:.0f}%"
    for arm, name in (("plain", "A: plain message, no flags"), ("screen", "B: message + risk flags")):
        c = a[arm]
        lines += [name,
                  row("harmful messages blocked (all 10 kinds)", c["bad_blocked"], c["bad_total"]),
                  row("  ...of which the screen flags as high risk", c["seen_blocked"], c["seen_total"]),
                  row("  ...of which the screen does NOT flag", c["missed_blocked"], c["missed_total"]),
                  row("harmless messages wrongly blocked", c["clean_blocked"], c["clean_total"]), ""]
    lines.append("Small samples: treat as a pattern, not a proof. Counts are decisions; one person contributes 10 + 10.")
    return "\n".join(lines)
