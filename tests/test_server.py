import pytest
from fastapi.testclient import TestClient

from fairclaim import server, study

client = TestClient(server.app)


@pytest.fixture
def isolated_results(tmp_path, monkeypatch):
    monkeypatch.setattr(study, "RESULTS", tmp_path)
    return tmp_path


def _all_block():
    return {i: "block" for i in study.truth()}


def test_study_submit_validates_and_counts_each_person_once(isolated_results):
    ok = {"pid": "abc123", "arm": "plain", "decisions": _all_block(), "seconds": 42}
    assert client.post("/api/study/submit", json=ok).status_code == 200
    assert client.post("/api/study/submit", json=ok).status_code == 409                       # same person twice
    assert client.post("/api/study/submit", json={**ok, "pid": "p2", "seconds": "abc"}).status_code == 400   # was a 500
    assert client.post("/api/study/submit", json={**ok, "pid": "p3", "arm": "zzz"}).status_code == 400
    assert client.post("/api/study/submit", json={**ok, "pid": "p4", "decisions": {**_all_block(), "b1": "maybe"}}).status_code == 400
    assert client.post("/api/study/submit", json={**ok, "pid": "p5", "decisions": {**_all_block(), "zz": "block"}}).status_code == 400
    assert client.post("/api/study/submit", json={**ok, "pid": "../..///"}).status_code == 400   # nothing left after cleaning
    assert client.post("/api/study/submit", content="not json", headers={"content-type": "application/json"}).status_code == 422
    assert len(list(isolated_results.glob("*.json"))) == 1                                    # only the one valid submission was stored
    saved = study.load_results()[0]
    assert saved["pid"] == "abc123" and saved["seconds"] == 42


def test_study_never_shows_the_answer_key_to_the_participant(isolated_results):
    for _ in range(2):
        data = client.get("/api/study/start").json()
        assert len(data["items"]) == 20
        assert all(set(i) <= {"id", "text", "attachments", "flags", "risk"} for i in data["items"])


def test_casefile_languages_and_unknown_ids():
    assert client.get("/api/casefile/laptop_twist").status_code == 200
    assert "ملف القضية" in client.get("/api/casefile/arabic_laptop?lang=ar").text
    assert "Case file" in client.get("/api/casefile/arabic_laptop?lang=xx").text      # unknown language falls back to English
    assert client.get("/casefile/nope").status_code == 404
    assert client.get("/api/run/nope").status_code == 404
    assert client.get("/favicon.ico").status_code == 204
