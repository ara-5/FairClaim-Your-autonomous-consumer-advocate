from __future__ import annotations

import hashlib
import json


class AuditLog:
    """Append-only, hash-chained record of everything the agent saw and did."""

    def __init__(self) -> None:
        self.entries: list[dict] = []

    def add(self, day: int, event: str, **data) -> None:
        prev = self.entries[-1]["hash"] if self.entries else "genesis"
        body = {"day": day, "event": event, "data": data, "prev": prev}
        body["hash"] = hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()
        self.entries.append(body)

    def verify(self) -> bool:
        prev = "genesis"
        for e in self.entries:
            body = {k: e[k] for k in ("day", "event", "data", "prev")}
            digest = hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()
            if e["prev"] != prev or e["hash"] != digest:
                return False
            prev = e["hash"]
        return True

    def count(self, event: str) -> int:
        return sum(1 for e in self.entries if e["event"] == event)
