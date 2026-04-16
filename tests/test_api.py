"""Tests for FastAPI endpoints (no LLM required)."""

from fastapi.testclient import TestClient

from agri_chatbot.api.app import app

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["service"] == "AgriChat BF"


def test_chat_empty_question():
    resp = client.post("/chat", json={"question": ""})
    assert resp.status_code == 400


def test_chat_missing_body():
    resp = client.post("/chat")
    assert resp.status_code == 422


def test_ingest_unsupported_format():
    resp = client.post(
        "/ingest",
        files={"file": ("test.exe", b"fake content", "application/octet-stream")},
    )
    assert resp.status_code == 400
    assert "Unsupported" in resp.json()["detail"]
