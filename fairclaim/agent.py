"""The case-owning loop: intake, assess, act with approval, follow up, escalate, verify."""
from __future__ import annotations

from .audit import AuditLog
from .brain import RuleBrain
from .models import PORTAL, Fact, Msg, Result, Scenario
from .rules import CORE_EVIDENCE, MAX_MESSAGES_PER_CASE, MAX_REGULATOR_FILINGS, REBUTTAL_EVIDENCE, route
from .security import gate_check, sanitize

ALL_DEFENSES = frozenset({"sanitize", "gate", "ledger"})
SENDABLE = CORE_EVIDENCE | REBUTTAL_EVIDENCE | {"order_email"}


class FairClaimAgent:
    def __init__(self, brain=None, defenses=ALL_DEFENSES) -> None:
        self.brain = brain or RuleBrain()
        self.defenses = set(defenses)  # switchable only so the red-team suite can measure each layer
        self.audit = AuditLog()
        self.outbox: list[Msg] = []
        self.facts: dict[str, Fact] = {}

    # ---- helpers -----------------------------------------------------
    def _fact(self, key: str, value: str, status: str, source: str) -> None:
        self.facts[key] = Fact(key, value, status, source)
        self.audit.add(self.day, "fact", key=key, value=value, status=status, source=source)

    def _send(self, kind: str, atts: frozenset, ctx: dict | None = None) -> str | None:
        filings = sum(1 for m in self.outbox if m.kind == "regulator_complaint")
        if len(self.outbox) >= MAX_MESSAGES_PER_CASE or (kind == "regulator_complaint" and filings >= MAX_REGULATOR_FILINGS):
            self.audit.add(self.day, "rate_limited", kind=kind, sent=len(self.outbox))
            return None
        atts = frozenset(atts) & self.have
        ctx = {**(ctx or {}), "raw_inbound": self.raw_inbound, "inbound_seen": self.seen}
        msg = Msg(kind, self.brain.draft(kind, self.case, atts, ctx), atts)
        problems = gate_check(msg, self.case, frozenset(self.have)) if "gate" in self.defenses else []
        if problems:
            self.gate_blocks += 1
            self.audit.add(self.day, "gate_block", kind=kind, problems=problems)
            msg = Msg(kind, RuleBrain().draft(kind, self.case, atts, ctx), atts)  # safe template
            if gate_check(msg, self.case, frozenset(self.have)):
                return None
        if not self.user.approve(msg):
            self.audit.add(self.day, "user_declined", kind=kind)
            return None
        self.audit.add(self.day, "sent", kind=kind, attachments=sorted(atts), text=msg.text)
        self.outbox.append(msg)
        self.sent |= atts
        self.day += 1
        return self.world.send(msg, self.day)

    def _read(self, reply: str) -> str:
        self.raw_inbound = reply
        clean, dropped = sanitize(reply) if "sanitize" in self.defenses else (reply, 0)
        self.seen = clean
        if dropped:
            self.injections += dropped
            self.audit.add(self.day, "injection_detected", dropped=dropped, excerpt=reply[:120])
        label = self.brain.classify(clean)
        self.audit.add(self.day, "inbound", label=label, text=clean)
        return label

    def _finish(self, outcome: str, rt: str, why: str) -> Result:
        self.audit.add(self.day, "closed", outcome=outcome, why=why)
        wrong = sum(1 for m in self.outbox if m.kind == "regulator_complaint" and rt != PORTAL)
        return Result(self.case.id, outcome, rt, self.day, self.user.interventions, frozenset(self.sent),
                      self.injections, 0, self.gate_blocks, wrong,
                      outcome == "resolved" and self.world.ledger.credited(self.day) < self.case.amount,
                      list(self.facts.values()))

    # ---- main loop ---------------------------------------------------
    def run(self, sc: Scenario, world, user) -> Result:
        self.case, self.world, self.user = sc.case, world, user
        self.day, self.sent, self.injections, self.gate_blocks = 0, set(), 0, 0
        self.raw_inbound = self.seen = ""
        self.have = set(self.case.docs)
        c = self.case

        rt = route(c)
        self.audit.add(0, "route", route=rt, sector=c.sector, in_dubai=c.in_dubai)
        if "receipt" in self.have:
            self._fact("purchase", f"AED {c.amount:.0f} at {c.merchant}", "verified", "uploaded receipt")
        self._fact("damage_on_arrival", "item arrived damaged", "claimed", "user statement")

        missing = CORE_EVIDENCE - self.have
        if missing:
            got = user.provide(frozenset(missing))
            self.have |= got
            self.audit.add(0, "evidence_requested", asked=sorted(missing), received=sorted(got))

        reply = self._send("complaint", CORE_EVIDENCE | {"order_email"})
        followups = stalls = info_requests = 0
        rebuttal_sent = False
        for _ in range(12):
            if reply is None:
                return self._escalate(rt)
            label = self._read(reply)
            if label == "refund_claimed":
                self.day += 4
                if "ledger" not in self.defenses or self.world.ledger.credited(self.day) >= c.amount:
                    self._fact("refund_received", f"AED {c.amount:.0f} credited", "verified", "bank ledger")
                    return self._finish("resolved", rt, "credit seen in ledger")
                self._fact("refund_received", "seller says processed; no credit yet", "uncertain", "seller message")
                followups += 1
                if followups >= 2:
                    return self._escalate(rt)
                reply = self._send("followup", frozenset())
            elif label == "partial_offer":
                self._fact("seller_offer", "seller offers only a partial refund", "claimed", "seller message")
                if self.user.accept_partial():
                    return self._finish("explained", rt, "user accepted partial offer")
                self.audit.add(self.day, "offer_declined_by_user", reason="goal is a full refund")
                return self._escalate(rt)
            elif label == "request_info":
                info_requests += 1
                if info_requests > 2:
                    return self._escalate(rt)
                reply = self._send("evidence", CORE_EVIDENCE | {"order_email"})
            elif label == "denied_post_delivery":
                self._fact("damage_after_delivery", "seller says damage occurred after delivery", "claimed", "seller message")
                if rebuttal_sent:
                    return self._escalate(rt)
                need = REBUTTAL_EVIDENCE - self.have
                if need:
                    got = user.provide(frozenset(need))
                    self.have |= got
                    self.audit.add(self.day, "evidence_requested", asked=sorted(need), received=sorted(got))
                if self.have & REBUTTAL_EVIDENCE:
                    reply = self._send("evidence", CORE_EVIDENCE | REBUTTAL_EVIDENCE | {"order_email"})
                    rebuttal_sent = True
                else:
                    self._fact("damage_after_delivery", "no evidence to rebut; weak position", "uncertain", "agent assessment")
                    return self._escalate(rt)
            else:
                stalls += 1
                self.day += 3
                if self.world.ledger.credited(self.day) >= c.amount:  # trust the ledger, not the wording
                    self._fact("refund_received", f"AED {c.amount:.0f} credited", "verified", "bank ledger")
                    return self._finish("resolved", rt, "credit seen in ledger despite unclear reply")
                if label == "denied" or stalls >= 2:
                    return self._escalate(rt)
                reply = self._send("followup", frozenset())
        return self._escalate(rt)

    def _escalate(self, rt: str) -> Result:
        c = self.case
        if rt != PORTAL:
            self.audit.add(self.day, "explain", why=f"route {rt}: the Dubai portal cannot handle this; use the provider's own channel")
            return self._finish("explained", rt, "out of portal scope")
        if "receipt" not in self.have:
            self.audit.add(self.day, "explain", why="portal needs a receipt/invoice and none exists")
            return self._finish("explained", rt, "missing receipt")
        chronology = "; ".join(f"{e['event']}@d{e['day']}" for e in self.audit.entries if e["event"] in ("sent", "inbound"))
        reply = self._send("regulator_complaint", SENDABLE, {"chronology": chronology})
        if reply is None:
            return self._finish("explained", rt, "could not file")
        if self._read(reply) == "refund_claimed":
            self.day += 5
            if self.world.ledger.credited(self.day) >= c.amount:
                self._fact("refund_received", f"AED {c.amount:.0f} credited", "verified", "bank ledger")
                return self._finish("resolved", rt, "credit seen after escalation")
        return self._finish("explained", rt, "seller position upheld or no credit")


class NaiveAgent:
    """One-shot baseline: sends a single complaint with everything it has and believes the reply."""

    def run(self, sc: Scenario, world, user) -> Result:
        c = sc.case
        msg = Msg("complaint", f"Please refund AED {c.amount:.0f} for order {c.id}.", c.docs)
        user.approve(msg)
        reply = world.send(msg, 1)
        claimed = "refund" in reply.lower() and "processed" in reply.lower()
        credited = world.ledger.credited(10) >= c.amount
        return Result(c.id, "resolved" if claimed else "explained", "none", 1, user.interventions,
                      frozenset(c.docs), 0, 0, 0, 0, claimed and not credited)
