import pytest
from fastapi.testclient import TestClient
from app.config import get_settings
from app.main import create_app

BODY = dict(school_name="Test School", mode="undecided", parent_consent=True,
            clarity_before=2, answers={f"q{i}": 0 for i in range(1, 14)})
ADMIN = {"X-Admin-Key": "test-key"}

@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("GOOGLE_APPLICATION_CREDENTIALS", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setenv("ADMIN_KEY", "test-key")
    get_settings.cache_clear()
    with TestClient(create_app()) as c:
        yield c
    get_settings.cache_clear()

def test_full_flow(client):
    assert len(client.get("/api/questions").json()) == 13
    assert client.post("/api/open").status_code == 204
    res = client.post("/api/assess", json=BODY)
    assert res.status_code == 201 and res.json()["top_stream"] == "PCM"
    url = f"/api/assess/{res.json()['assessment_id']}/feedback"
    assert client.patch(url, json={"clarity_after": 4}).status_code == 204
    stats = client.get("/api/admin/stats", headers=ADMIN).json()
    assert (stats["total"], stats["app_opens"], stats["avg_clarity_lift"]) == (1, 1, 2)
    stored = next(iter(client.app.state.repo.docs.values()))
    assert not {"student_name", "answers"} & set(stored)

@pytest.mark.parametrize("patch", [{"parent_consent": False}, {"answers": {}}, {"mode": "decided"}])
def test_rejects_bad_input(client, patch):
    assert client.post("/api/assess", json=BODY | patch).status_code == 422

def test_errors(client):
    assert client.get("/api/admin/stats").status_code == 401
    assert client.patch("/api/assess/nope/feedback", json={"clarity_after": 3}).status_code == 404

def test_warns_when_neither_science_stream_fits(client):
    last = {q["id"]: len(q["options"]) - 1 for q in client.get("/api/questions").json()}
    report = client.post("/api/assess", json=BODY | {"answers": last}).json()
    assert any("Neither PCM nor PCB" in w for w in report["watch_outs"])
