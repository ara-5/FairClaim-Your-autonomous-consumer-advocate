"""Standing user preferences and cross-case memory about sellers. Both are plain JSON the user can read and delete."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

TONES = ("formal", "firm", "friendly")
LANGS = ("en", "ar")


@dataclass
class UserPrefs:
    tone: str = "formal"            # how drafts sound
    min_partial_pct: int = 100      # smallest partial refund the user would accept (100 = never accept partial)
    escalate_after: int = 2         # unanswered follow-ups tolerated before escalating
    lang: str = "en"                # language of drafted messages: en | ar

    def __post_init__(self) -> None:
        if self.tone not in TONES:
            raise ValueError(f"tone must be one of {TONES}")
        if self.lang not in LANGS:
            raise ValueError(f"lang must be one of {LANGS}")
        if not 1 <= self.min_partial_pct <= 100 or self.escalate_after < 1:
            raise ValueError("min_partial_pct must be 1-100 and escalate_after >= 1")


class Memory:
    """What the agent has learned about sellers from the user's past cases."""

    def __init__(self, path: str | None = None) -> None:
        self.path = Path(path) if path else None
        self.sellers: dict[str, dict] = {}
        if self.path and self.path.exists():
            self.sellers = json.loads(self.path.read_text(encoding="utf-8")).get("sellers", {})

    def seller(self, merchant: str) -> dict:
        return self.sellers.get(merchant, {"cases": 0, "escalations": 0, "resolved": 0, "days": 0})

    def uncooperative(self, merchant: str) -> bool:
        return self.seller(merchant)["escalations"] >= 1

    def record(self, merchant: str, outcome: str, escalated: bool, days: int) -> None:
        s = self.seller(merchant)
        self.sellers[merchant] = {
            "cases": s["cases"] + 1,
            "escalations": s["escalations"] + int(escalated),
            "resolved": s["resolved"] + int(outcome in ("resolved", "settled_partial")),
            "days": s["days"] + days,
        }
        if self.path:
            self.path.write_text(json.dumps({"sellers": self.sellers}, indent=1), encoding="utf-8")

    def forget(self) -> None:
        self.sellers = {}
        if self.path and self.path.exists():
            self.path.unlink()


def prefs_dict(p: UserPrefs) -> dict:
    return asdict(p)
