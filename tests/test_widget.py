from api.widget import app
from fastapi.testclient import TestClient


def test_widget(monkeypatch):
    client = TestClient(app, base_url="http://localhost")
    monkeypatch.setenv("OMNIDIM_API_KEY", "a" * 32)
    for key in ("", "a" * 32, "<script>" * 4):
        monkeypatch.setenv("OMNIDIM_WIDGET_KEY", key)
        assert client.get("/").status_code == 503
    monkeypatch.setenv("OMNIDIM_WIDGET_KEY", "b" * 32)
    page = client.get("/")
    assert page.status_code == 200
    assert "a" * 32 not in page.text
    assert "b" * 32 in page.text
    assert "<script src=" not in page.text
    assert client.get("/api/v1/cases").status_code == 404
