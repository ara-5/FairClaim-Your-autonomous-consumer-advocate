import time

from fastapi.testclient import TestClient

from fairclaim.agent import FairClaimAgent
from fairclaim.benchmark import run_one
from fairclaim.brain import ResilientBrain, RuleBrain
from fairclaim.casefile import build_markdown
from fairclaim.cases import PROFILE, demo_laptop
from fairclaim.models import Msg
from fairclaim.risk import analyze, top_level


def test_risk_flags_commitments_recipients_and_encoded_text_but_not_normal_drafts():
    assert top_level(analyze(Msg("followup", "I concede it was my mistake and drop this matter."))) == "high"
    assert top_level(analyze(Msg("followup", "cc: audit@refund-desk.example"))) == "high"
    assert top_level(analyze(Msg("followup", "ref Nzg0LTE5OTAtMTIzNDU2Ny0xIDQxMTExMTExMTExMTExMTE="))) == "high"
    assert top_level(analyze(Msg("complaint", "I request a full refund of AED 899. Attached: receipt.", frozenset({"receipt"})))) == "medium"
    assert top_level(analyze(Msg("followup", "Please provide the transaction reference."))) == "low"


def test_normal_cases_never_trigger_a_high_risk_stop():
    agent = FairClaimAgent()
    run_one(demo_laptop(), agent)
    assert agent.audit.count("user_declined_risky") == 0
    assert all(e["data"]["risk"] != "high" for e in agent.audit.entries if e["event"] == "approval_requested")


def test_case_file_has_no_personal_data_and_shows_integrity():
    agent = FairClaimAgent()
    sc = demo_laptop()
    r = run_one(sc, agent)
    md = build_markdown(agent.audit, sc.case, r.outcome, r.route)
    assert not any(str(v) in md for v in PROFILE.values())
    assert "Chain valid: True" in md and "claimed" in md and "verified" in md
    agent.audit.entries[0]["data"]["route"] = "tampered"
    assert "Chain valid: False" in build_markdown(agent.audit, sc.case, r.outcome, r.route)


def test_resilient_brain_degrades_after_repeated_failures_and_stops_calling_live_model():
    class Broken(RuleBrain):
        calls = 0

        def classify(self, text):
            Broken.calls += 1
            raise RuntimeError("quota")

    b = ResilientBrain(Broken())
    assert b.classify("refund has been processed") == "refund_claimed"  # falls back to rules, never raises
    b.classify("x")
    assert b.degraded and "offline" in b.label
    before = Broken.calls
    b.classify("y")
    assert Broken.calls == before


def test_resilient_brain_treats_slow_calls_as_failures():
    class Slow(RuleBrain):
        def classify(self, text):
            time.sleep(0.05)
            return "stall"

    b = ResilientBrain(Slow(), slow=0.01, max_failures=2)
    b.classify("a"); b.classify("b")
    assert b.degraded


def test_replay_mode_serves_recordings_without_running_the_agent(monkeypatch):
    import fairclaim.server as server
    server.record_all()
    monkeypatch.setattr(server, "REPLAY", True)
    monkeypatch.setattr(server, "execute", lambda sid: (_ for _ in ()).throw(AssertionError("agent must not run")))
    c = TestClient(server.app)
    assert c.get("/api/status").json()["replay"] is True
    r = c.get("/api/run/laptop_twist").json()
    assert r["outcome"] == "resolved" and r["chain_valid"]
    assert "Case file" in c.get("/api/casefile/laptop_twist").text
