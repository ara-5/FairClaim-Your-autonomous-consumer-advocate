import time

from fastapi.testclient import TestClient

from fairclaim.agent import FairClaimAgent
from fairclaim.benchmark import run_one
from fairclaim.brain import OllamaBrain, ResilientBrain, RuleBrain, fallback_count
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


def test_replay_mode_serves_recordings_without_running_the_agent(monkeypatch, tmp_path):
    import fairclaim.server as server
    # Record into a temporary folder: the committed recordings are what the stage demo replays,
    # and a test run must never overwrite them (it did, with "OCR unavailable" fixture text).
    monkeypatch.setattr(server, "RECORDINGS", tmp_path)
    server.record_all()
    assert len(list(tmp_path.glob("*.json"))) == len(server.all_scenarios())
    monkeypatch.setattr(server, "REPLAY", True)
    monkeypatch.setattr(server, "execute", lambda sid: (_ for _ in ()).throw(AssertionError("agent must not run")))
    c = TestClient(server.app)
    assert c.get("/api/status").json()["replay"] is True
    r = c.get("/api/run/laptop_twist").json()
    assert r["outcome"] == "resolved" and r["chain_valid"]
    assert "Case file" in c.get("/api/casefile/laptop_twist").text


def test_ollama_brain_refuses_cloud_models(monkeypatch):
    import pytest
    from fairclaim.brain import OllamaBrain
    monkeypatch.setenv("OLLAMA_MODEL", "glm-5.2:cloud")
    monkeypatch.delenv("OLLAMA_ALLOW_CLOUD", raising=False)
    with pytest.raises(ValueError, match="cloud"):
        OllamaBrain()


def test_ollama_brain_uses_model_label_caches_it_and_falls_back_on_bad_output(tmp_path, monkeypatch):
    from fairclaim.brain import OllamaBrain
    monkeypatch.setenv("OLLAMA_MODEL", "fake:1b")
    answers = iter(['{"label": "refund_claimed"}', "not json"])
    monkeypatch.setattr(OllamaBrain, "_post", lambda self, payload, timeout=60: {"message": {"content": next(answers)}})
    b = OllamaBrain(cache_path=str(tmp_path / "c.json"))   # warm-up consumes the first answer
    assert b.classify("Refund approved, funds on the way.") == "stall"  # bad output -> rule fallback (rules say stall), not cached
    assert "Refund approved, funds on the way." not in b.cache


def test_evalset_labels_are_valid_and_rules_score_is_reported_honestly():
    from fairclaim.brain import LABELS
    from fairclaim.evalset import EVAL, EVAL_V2, accuracy
    assert all(label in LABELS for _, label in EVAL + EVAL_V2)
    assert not {t for t, _ in EVAL} & {t for t, _ in EVAL_V2}  # the two sets share no messages
    assert accuracy(RuleBrain().classify, EVAL_V2)["accuracy"] < 50  # keyword rules do not generalise


def test_answers_that_quietly_fall_back_to_rules_are_counted(tmp_path, monkeypatch):
    # A live model that times out must not pass off the rules' answers as its own (seen when another program
    # was using the GPU: half the answers came from the rules under the model's name).
    def unreachable(self, payload, timeout=60):
        raise TimeoutError("model busy")
    monkeypatch.setattr(OllamaBrain, "_post", lambda self, payload, timeout=60: {"message": {"content": '{"label": "stall"}'}})
    live = OllamaBrain(cache_path=str(tmp_path / "cache.json"))
    brain = ResilientBrain(live, slow=60)
    brain.classify("We are looking into it.")
    assert fallback_count(brain) == 0
    monkeypatch.setattr(OllamaBrain, "_post", unreachable)
    brain.classify("Refund sent today.")
    brain.classify("Refund sent yesterday.")
    assert fallback_count(brain) == 2
    assert brain.classify("Refund sent last week.") in {"refund_claimed", "stall"}  # still answers, from the rules
    assert fallback_count(brain) == 3
    assert fallback_count(RuleBrain()) == 0



def test_receipt_ocr_is_not_reported_available_without_pillow(monkeypatch):
    # ocr() needs Pillow; without it every read failed quietly while the stage check said "OCR available".
    import sys
    from fairclaim import receipt
    monkeypatch.setitem(sys.modules, "PIL", None)   # makes "import PIL" raise ImportError
    assert receipt.ocr_available() is False
