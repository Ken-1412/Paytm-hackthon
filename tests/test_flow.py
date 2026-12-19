import io
import statistics
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfReader

from api import main as m

base = "/api/v1"


def client():
    x = TestClient(m.app, headers={"origin": "http://testserver"})
    x.get(base + "/catalog")
    return x


@pytest.fixture(autouse=True)
def start(tmp_path, monkeypatch):
    global x, c, url
    monkeypatch.setattr(m, "db", str(tmp_path / "test.sqlite"))
    m.migrate()
    x = client()
    c = x.post(
        base + "/cases",
        json=dict(
            institutionId="ALP",
            payerRole="parent",
            funding="self",
            consent=True,
            consentVersion="v1",
        ),
    ).json()
    url = base + "/cases/" + c["id"]


def act(path, body=None, method="POST", status=200, version=None, **kw):
    global c
    r = x.request(
        method,
        url + path,
        json=body,
        headers={
            "if-match": f'"{version or c["rowVersion"]}"',
            "idempotency-key": "key",
        },
        **kw,
    )
    assert r.status_code == status, r.text[:200]
    if status in [200, 201] and "voice-session" not in path:
        c = r.json()
    return r


def upload(slot="invoice", n=1, ext="txt", change=None, status=200, mime=None):
    data = Path(f"fixtures/{n}/{slot}.{ext}").read_bytes()
    if change:
        data = change(data)
    act(
        "/documents/" + slot,
        method="PUT",
        files={
            "file": (
                "renamed." + ext,
                data,
                mime or ("application/pdf" if ext == "pdf" else "text/plain"),
            )
        },
        status=status,
    )


def run(state="READY", code=None):
    act("/analyze", dict(inputRevision=c["inputRevision"]))
    assert c["state"] == state, c["findings"]
    if code:
        assert code in [f["code"] for f in c["findings"]]


def load(n=1):
    for slot in ["offer", "invoice"]:
        upload(slot, n, "pdf")


def quotes(status=200):
    act("/quotes", dict(analysisId=c["analysisId"]), status=status)


def choose():
    act("/selection", dict(quoteId=c["quotes"][0]["id"]), "PUT")


def test_01_02():
    load(0)
    run("BLOCKED", "C05")
    assert c["expected"] == "03124567 Aanya Rao 27S"
    quotes(409)
    act(
        "/submissions",
        dict(quoteId="fake", inputRevision=3, acknowledged=True),
        status=409,
    )
    assert x.get(url + "/packet.pdf").status_code == 409
    d = c["documents"]["offer"]
    upload()
    run()
    assert c["documents"]["offer"] == d and any(
        e["event"] == "BLOCKED" and e["codes"] == "C05" for e in c["events"]
    )


def test_03():
    act("", dict(institutionId="NEK", payerRole="parent", funding="self"), "PATCH")
    load(4)
    run()
    upload(n=4, change=lambda b: b.replace(b"27S 03124567", b"03124567 27S"))
    run("BLOCKED", "C05")


@pytest.mark.parametrize(
    "a,b,code",
    [
        ("4412", "4413", "C04"),
        ("03124567", "3124567", "C02"),
        ("6.000", "6.001", "C03"),
        ("6.000,00", "6,000.00", None),
    ],
)
def test_04_05(a, b, code):
    upload("offer")
    upload(change=lambda data: data.replace(a.encode(), b.encode()))
    run("BLOCKED" if code else "READY", code)


def test_06():
    act("", dict(institutionId="ALP", payerRole="parent", funding="loan"), "PATCH")
    load()
    run("NEEDS_EVIDENCE")
    upload("loan")
    run()


def test_07():
    load(5)
    run("NEEDS_EVIDENCE")
    from reportlab.pdfgen.canvas import Canvas

    buf = io.BytesIO()
    p = Canvas(buf)
    p.showPage()
    p.save()
    for data in [b"%PDF-bad", buf.getvalue()]:
        upload(ext="pdf", change=lambda b: data, status=422)
    upload(mime="image/png", status=415)
    run("NEEDS_EVIDENCE")


def test_08_09(monkeypatch):
    load()
    run()
    quotes()
    assert [q["subtotal"] for q in c["quotes"]] == [57180000, 57230000]
    choose()
    act("/analyze", dict(inputRevision=3), status=412, version=1)
    stamp = c["origin"] + (
        c["quotes"][0]["expires"]
        - m.now(c["origin"])
        .replace(hour=4, minute=30, second=0, microsecond=0)
        .timestamp()
    )
    monkeypatch.setattr(m.time, "time", lambda: stamp)
    assert x.get(url).json()["state"] == "READY"


def test_deadline(monkeypatch):
    load()
    run()
    for h, n in [(36, 1), (12, 0)]:
        monkeypatch.setattr(
            m.rules,
            "now",
            lambda origin: m.rules.datetime.fromtimestamp(
                c["values"]["invoice"]["due"] - 3600 * h, m.rules.ZoneInfo("UTC")
            ),
        )
        quotes()
        assert len(c["quotes"]) == n


def test_10_11():
    load()
    run()
    quotes()
    choose()
    body = dict(inputRevision=3, acknowledged=True, quoteId=c["selected"]["id"])
    for _ in range(2):
        act("/submissions", body, status=201, version=6)
    assert sum(e["event"] == "SUBMITTED" for e in c["events"]) == 1
    t = time.perf_counter()
    pdf = PdfReader(io.BytesIO(x.get(url + "/packet.pdf").content))
    print("export", time.perf_counter() - t)
    assert (
        len(pdf.pages) == 2
        and all(
            word in pdf.pages[0].extract_text()
            for word in ["₹571800.00", "€6000.00", "03124567"]
        )
        and "Empfängerkennung" in pdf.pages[1].extract_text()
    )
    assert client().get(url).status_code == 404
    act("?confirm=true", method="DELETE", status=204)
    assert x.get(url).status_code == 404


def test_12(monkeypatch):
    load()
    with monkeypatch.context() as p:
        p.setattr(m, "models", None)
        act("/analyze", dict(inputRevision=3), status=503)
    run()


def test_voice(monkeypatch):
    load(0)
    run("BLOCKED")
    for k, v in dict(
        VOICE_ENABLED="true", OMNIDIM_AGENT_ID="123", OMNIDIM_API_KEY="stub"
    ).items():
        monkeypatch.setenv(k, v)

    def post(*args, **kw):
        assert "03124567" not in str(kw) and "Aanya" not in str(kw)
        variables = kw["json"]["custom_variables"]
        assert variables["__languages"][:2] == ["Hindi", "English (India)"]
        assert "student number first" in variables["reason"]
        if mode == 1:
            raise TimeoutError
        return m.voice.httpx.Response(
            401 if mode == 2 else 200,
            json={"ws_url": "wss://example.invalid"},
            request=m.voice.httpx.Request("POST", args[0]),
        )

    monkeypatch.setattr(m.voice.httpx, "post", post)
    for mode, status in enumerate([200, 503, 503, 429]):
        act(
            "/voice-session",
            dict(
                inputRevision=3,
                language="hi",
                voiceConsent=True,
                retentionReviewed=True,
            ),
            status=status,
        )


def test_voice_english_after_repair(monkeypatch):
    load(0)
    run("BLOCKED")
    upload()
    run()
    quotes()
    monkeypatch.setenv("OMNIDIM_AGENT_ID", "123")
    monkeypatch.setenv("OMNIDIM_API_KEY", "stub")
    monkeypatch.setenv("VOICE_ENABLED", "true")
    sent = []

    def post(url, **kwargs):
        sent.append(kwargs["json"]["custom_variables"])
        return m.voice.httpx.Response(
            200,
            json={"ws_url": "wss://example.invalid"},
            request=m.voice.httpx.Request("POST", url),
        )

    monkeypatch.setattr(m.voice.httpx, "post", post)
    body = dict(
        inputRevision=c["inputRevision"],
        language="en",
        voiceConsent=True,
        retentionReviewed=True,
    )
    act("/voice-session", {**body, "retentionReviewed": False}, status=422)
    act("/voice-session", {**body, "voiceConsent": False}, status=422)
    act("/voice-session", {**body, "inputRevision": 3}, status=409)
    act("/voice-session", body)
    assert len(sent) == 1
    assert sent[0]["__languages"][:2] == ["English (India)", "Hindi"]
    assert "Cedar costs 500.00 INR less" in sent[0]["quote_comparison"]
    assert "48 hours shorter" in sent[0]["quote_comparison"]
    assert x.get(url).json()["selected"] is None


def test_privacy_and_partial_upload():
    upload("offer")
    upload(change=lambda b: b + b"\nAccount number: 123456789012", status=422)
    upload(change=lambda b: b"x" * 5242881, status=413)
    run("NEEDS_EVIDENCE")
    assert list(c["documents"]) == ["offer"]
    assert (
        x.post(
            url + "/analyze", headers={"Origin": "https://example.invalid"}
        ).status_code
        == 403
    )


def test_loan_conflict_and_negative_amount():
    act("", dict(institutionId="ALP", payerRole="parent", funding="loan"), "PATCH")
    upload("offer")
    upload("loan", change=lambda b: b.replace(b"03124567", b"03124568"))
    upload(change=lambda b: b.replace(b"100,00", b"-100,00"))
    run("BLOCKED", "C03")
    assert any(f["code"] == "C02" for f in c["findings"])


def test_upload_does_not_lock_or_overwrite_concurrent_edit(monkeypatch):
    original = m.model.infer

    def concurrent(models, pages):
        act("", dict(institutionId="NEK", payerRole="parent", funding="self"), "PATCH")
        return original(models, pages)

    monkeypatch.setattr(m.model, "infer", concurrent)
    upload(status=412)
    saved = x.get(url).json()
    assert saved["institutionId"] == "NEK" and not saved["documents"]


@pytest.mark.parametrize("date", ["15. März 2027", "15.03.2027", "2027-03-15"])
def test_table_and_german_dates(date):
    upload("offer")
    upload(
        change=lambda data: data.replace(b": ", b"\t").replace(
            b"15 March 2027", date.encode()
        )
    )
    run()
    assert c["values"]["invoice"]["due"] == m.rules.deadline("15 March 2027")


@pytest.mark.parametrize(
    "extra,code,state",
    [
        ("Total due EUR 6,100.00", "C01", "NEEDS_EVIDENCE"),
        ("Recipient code\nALP-DEMO-4413", "C04", "BLOCKED"),
        ("Student ID — 03124568", "C02", "BLOCKED"),
    ],
)
def test_conflicting_rows(extra, code, state):
    upload("offer")
    upload(change=lambda data: data + b"\n" + extra.encode())
    run(state, code)
    quotes(409)


@pytest.mark.parametrize("timeout", [False, True])
def test_callback(monkeypatch, timeout):
    from uuid import uuid4

    load(0)
    run("BLOCKED")
    monkeypatch.setenv("VOICE_ENABLED", "true")
    monkeypatch.setenv("OMNIDIM_AGENT_ID", "123")
    monkeypatch.setenv("OMNIDIM_CALLBACK_AGENT_ID", "456")
    monkeypatch.setenv("OMNIDIM_API_KEY", "stub")
    sent = []

    def post(endpoint, **kwargs):
        sent.append(kwargs["json"])
        if timeout:
            raise TimeoutError
        return m.voice.httpx.Response(
            200,
            json={"success": True, "status": "dispatched"},
            request=m.voice.httpx.Request("POST", endpoint),
        )

    monkeypatch.setattr(m.voice.httpx, "post", post)
    body = dict(
        inputRevision=c["inputRevision"],
        number="+12025550123",
        requestId=str(uuid4()),
        language="hi",
        retentionReviewed=True,
        ownNumberConsent=True,
    )
    for field, value in [
        ("number", "+910000000000"),
        ("retentionReviewed", False),
        ("ownNumberConsent", False),
    ]:
        act("/callback", {**body, field: value}, status=422)
    act("/callback", {**body, "inputRevision": 1}, status=409)
    assert not sent
    response = act("/callback", body, status=502 if timeout else 202)
    assert body["number"] not in response.text
    act("/callback", body, status=409)
    act("/callback", {**body, "requestId": str(uuid4())}, status=429)
    assert len(sent) == 1 and sent[0]["agent_id"] == 456
    assert sent[0]["__languages"][:2] == ["Hindi", "English (India)"]
    context = sent[0]["call_context"]
    assert "student number first" in context["reason"]
    assert not any(x in str(context) for x in ["Aanya", "03124567", body["number"]])
    if not timeout:
        assert context["call_phrase"] == response.json()["phrase"]
    assert x.get(url).json()["state"] == "BLOCKED"
    assert body["number"].encode() not in Path(m.db).read_bytes()


def test_speed():
    times = []
    for _ in range(20):
        t = time.perf_counter()
        load()
        run()
        times.append(time.perf_counter() - t)
    print("p50/p95", statistics.median(times), sorted(times)[18])


@pytest.mark.parametrize(
    "school,status",
    [
        ("ALP", "ALLOWED"),
        ("NEK", "ALLOWED"),
        ("PORT", "REFERRED"),
        ("UNKNOWN", "UNSUPPORTED"),
        ("unlisted", "UNSUPPORTED"),
    ],
)
@pytest.mark.parametrize("funding", ["self", "loan"])
def test_channel_before_consent(school, status, funding):
    visitor = client()
    choices = {"institutionId": school, "funding": funding}
    result = visitor.post(base + "/eligibility", json=choices)
    assert result.status_code == 200
    data = result.json()
    assert data["status"] == status
    assert data["reason"] and data["nextAction"] and data["ruleVersion"]
    if status != "ALLOWED":
        response = visitor.post(
            base + "/cases",
            json=dict(**choices, payerRole="parent", consent=True, consentVersion="v1"),
        )
        assert response.status_code == 422
    assert visitor.get(base + "/cases").json() == []


def test_multilingual_calls():
    from typing import get_args

    assert set(get_args(m.voice.Language)) == set(m.voice.LANGUAGES)
    for code, name in m.voice.LANGUAGES.items():
        languages = m.voice.context(c, code)["__languages"]
        assert languages[0] == name
        assert len(languages) == len(set(languages)) == 27
        assert set(languages) == set(m.voice.LANGUAGES.values())
