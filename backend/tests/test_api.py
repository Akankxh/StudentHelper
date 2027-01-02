import fakeredis
import pytest
from fastapi.testclient import TestClient
from app.config import get_settings
from app.main import create_app
from app.questions import KINDS, QUESTIONS

BODY = dict(school_name="Test School", mode="undecided", parent_consent=True,
            clarity_before=2, answers={f"q{i}": 6 if kind == "pcm" else 0 for i, kind in enumerate(KINDS, 1)})
ADMIN = {"X-Admin-Key": "test-key"}

@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)  # tests must never touch the real database
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setenv("ADMIN_KEY", "test-key")
    monkeypatch.delenv("TURNSTILE_SECRET_KEY", raising=False)
    monkeypatch.setenv("REDIS_URL", "redis://fake")
    monkeypatch.setattr("app.ratelimit.connect", lambda url: fakeredis.FakeAsyncRedis(server=fakeredis.FakeServer()))
    get_settings.cache_clear()
    with TestClient(create_app()) as c:
        yield c
    get_settings.cache_clear()

def test_full_flow(client):
    assert len(client.get("/api/questions").json()) == 26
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
    last = {q["id"]: 0 if q["block"] == 1 else len(q["options"]) - 1 for q in client.get("/api/questions").json()}
    report = client.post("/api/assess", json=BODY | {"answers": last}).json()
    assert any("Neither PCM nor PCB" in w for w in report["watch_outs"])

def test_retry_is_counted_once(client):
    body = BODY | {"request_id": "3f1c2a9e-8f55-4a53-9a43-0d4f4f0f8a11"}
    first, second = (client.post("/api/assess", json=body).json() for _ in range(2))
    assert first["assessment_id"] == second["assessment_id"]
    assert client.get("/api/stats/public").json()["total_assessed"] == 1

def test_rejects_blank_school(client):
    assert client.post("/api/assess", json=BODY | {"school_name": "  \x00 "}).status_code == 422

def test_delete_my_data(client):
    aid = client.post("/api/assess", json=BODY).json()["assessment_id"]
    assert client.delete(f"/api/assess/{aid}").status_code == 204
    assert client.delete(f"/api/assess/{aid}").status_code == 404

def test_admin_guessing_is_limited(client):
    codes = [client.get("/api/admin/stats").status_code for _ in range(11)]
    assert codes[-1] == 429 and 429 not in codes[:-1]

def test_large_body_rejected(client):
    assert client.post("/api/assess", content=b"x" * 20_000).status_code == 413

def test_captcha_token_required(client):
    client.app.state.turnstile_secret = "secret"
    assert client.post("/api/assess", json=BODY).status_code == 403

def test_clear_interest_beats_lucky_guesses(client):
    # PCM activities rated 2 points higher than PCB, only the biology questions right.
    answers = {}
    for i, q in enumerate(client.get("/api/questions").json(), 1):
        kind, (_, _, options) = KINDS[i - 1], QUESTIONS[i - 1]
        if q["block"] == 1:
            answers[q["id"]] = {"pcm": 5, "pcb": 3}.get(kind, 3)
        elif q["block"] == 2:
            key = [points for _, points in options].index(1)
            answers[q["id"]] = key if kind == "bio" else len(options) - 1
        else:
            answers[q["id"]] = {"maths": 3, "theory": 0}.get(kind, 1)
    report = client.post("/api/assess", json=BODY | {"answers": answers}).json()
    assert report["top_stream"] == "PCM"
