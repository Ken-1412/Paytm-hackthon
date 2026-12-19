import json

import httpx
from fastapi.testclient import TestClient

from api.register_tool import register
from api.tuition_tool import PATH, answers, app


def test_guide(monkeypatch):
    client = TestClient(app)
    monkeypatch.delenv("PASSPORT_TOOL_TOKEN", raising=False)
    assert client.post(PATH).status_code == 503
    monkeypatch.setenv("PASSPORT_TOOL_TOKEN", "x" * 40)
    assert client.get(PATH + "?topic=ALP").status_code == 401
    assert client.post(PATH).status_code == 401
    client.headers["Authorization"] = "Bearer " + "x" * 40
    for query in ("", "topic=pay", "topic=ALP&topic=NEK", "topic=ALP&call_sid=test"):
        assert client.get(PATH + "?" + query).status_code == 422
    for topic in answers:
        assert (
            client.get(PATH, params={"topic": topic}).json()["answer"] == answers[topic]
        )
        assert (
            client.post(PATH, json={"topic": topic}).json()["answer"] == answers[topic]
        )
    assert client.post(PATH, json={"topic": "pay"}).status_code == 422
    r = client.post(PATH, json={"topic": "ALP", "case": "private"})
    assert r.status_code == 422 and "private" not in r.text
    assert client.post(PATH, content=b"x" * 1025).status_code == 413
    assert client.get("/api/v1/cases").status_code == 404


def test_register():
    calls = []

    def provider(req):
        calls.append(req.url.path)
        if req.url.path.endswith("custom-api"):
            data = json.loads(req.content)
            assert data["headers"][0]["value"] == "Bearer " + "x" * 40
            assert data["method"] == "GET"
            assert data["query_params"][0]["key"] == "topic"
            return httpx.Response(200, json={"success": True, "integration_id": 42})
        if req.method == "POST":
            assert json.loads(req.content) == {"integration_id": 42}
        return httpx.Response(200, json={"success": True})

    with httpx.Client(transport=httpx.MockTransport(provider)) as client:
        for existing in (None, 42):
            assert (
                register(client, "https://example.org" + PATH, "17", "x" * 40, existing)
                == 42
            )
    assert calls.count("/api/v1/integrations/custom-api") == 1
    assert calls.count("/api/v1/agents/17/integrations") == 2
