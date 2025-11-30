import io
from fastapi.testclient import TestClient

from app.main import app


def test_recognize_success(monkeypatch):
    """Ensure /recognize works when extractor returns a valid dict and calendar creation succeeds."""

    # stub functions
    async def fake_transcribe(file):
        return "帮我添加一个日程，明天10点和老板开会"

    def fake_extract(text):
        return {"title": "和老板开会", "date": "2025-11-28", "time": "10:00", "location": "办公室"}

    async def fake_create_event(title, date, time):
        return {"status": "success", "title": title, "date": date, "time": time}

    monkeypatch.setattr("app.routers.speech_routes.transcribe_audio", fake_transcribe)
    monkeypatch.setattr("app.routers.speech_routes.extract_entities", fake_extract)
    monkeypatch.setattr("app.routers.speech_routes.create_google_calendar_event", fake_create_event)

    client = TestClient(app)

    files = {"file": ("audio.wav", io.BytesIO(b"dummy"), "audio/wav")}
    resp = client.post("/recognize", files=files)

    assert resp.status_code == 200
    body = resp.json()
    assert body["entities"]["title"] == "和老板开会"
    assert body["status"] == "success"


def test_recognize_missing_fields(monkeypatch):
    """When extractor returns incomplete data, route should not crash and return error status."""

    async def fake_transcribe(file):
        return "some text"

    def fake_extract(text):
        return {"error": "No tool call returned"}

    monkeypatch.setattr("app.routers.speech_routes.transcribe_audio", fake_transcribe)
    monkeypatch.setattr("app.routers.speech_routes.extract_entities", fake_extract)

    client = TestClient(app)
    files = {"file": ("audio.wav", io.BytesIO(b"dummy"), "audio/wav")}
    resp = client.post("/recognize", files=files)

    assert resp.status_code == 200
    body = resp.json()
    # No result created => status should be "error"
    assert body["status"] == "error"
