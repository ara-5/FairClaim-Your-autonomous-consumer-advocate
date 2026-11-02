from fairclaim.agent import FairClaimAgent
from fairclaim.audit import AuditLog
from fairclaim.benchmark import run_one
from fairclaim.models import PORTAL, Scenario
from fairclaim.proactive import Email, Txn, demo_feed, scan


def run_scan(txns=None, emails=None, today=None, **kw):
    t, e, d = demo_feed()
    audit = AuditLog()
    found = scan(t if txns is None else txns, e if emails is None else emails, d if today is None else today, audit, **kw)
    return found, audit


def test_finds_real_duplicate_and_urgent_return_window_ranked_by_urgency():
    found, _ = run_scan()
    assert [s.kind for s in found] == ["return_window", "duplicate_charge"]
    assert found[0].deadline_day == 18 and "3 day(s) left" in found[0].title


def test_genuine_repeat_purchase_is_not_flagged():
    found, audit = run_scan()
    assert not any("Corner Cafe" in s.title for s in found)
    assert audit.count("suppressed") >= 1


def test_phishing_email_cannot_create_a_case_or_inject_text():
    found, audit = run_scan()
    assert audit.count("injection_detected") == 1
    assert not any("Quick-Mart" in s.title or "attacker" in s.title for s in found)
    assert all(s.case.merchant in {"TechHub Dubai", "HomeNest Dubai"} for s in found)  # merchants come from the bank only


def test_email_alone_without_bank_charges_creates_nothing():
    emails = [Email(5, "x@y.example", "Duplicate charge", "Shop-X charged you twice. You may return within 14 days. Condition: damaged.")]
    found, _ = run_scan(txns=[], emails=emails)
    assert found == []


def test_notification_limit_and_open_orders_are_respected():
    found, _ = run_scan(open_orders=frozenset({"ORD-6620"}))
    assert [s.kind for s in found] == ["duplicate_charge"]


def test_accepted_duplicate_charge_is_resolved_end_to_end_with_verified_credit():
    found, _ = run_scan()
    dup = next(s for s in found if s.kind == "duplicate_charge")
    sc = Scenario(dup.case, "stalling", frozenset(), PORTAL, True, frozenset())
    agent = FairClaimAgent()
    r = run_one(sc, agent)
    assert r.outcome == "resolved" and not r.closed_without_proof
    assert any("charged twice" in m.text for m in agent.outbox)
