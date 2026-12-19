import asyncio
import hashlib
import json
import os
import re
import secrets
import sqlite3
import subprocess
import sys
import time
import uuid
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from typing import Literal

import joblib
from fastapi import (
    APIRouter,
    Depends,
    FastAPI,
    HTTPException,
    Request,
    Response,
    UploadFile,
)
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, UUID4

from . import model, packet, rules, voice
from .catalog import Institution, Slot, directory, now, samples


def purge():
    with sqlite3.connect(db) as con:
        con.execute("PRAGMA foreign_keys=ON")
        con.execute("DELETE FROM sessions WHERE expires<=?", (time.time(),))


@asynccontextmanager
async def lifespan(app):
    async def cleanup():
        while True:
            await asyncio.to_thread(purge)
            await asyncio.sleep(60)

    worker = asyncio.create_task(cleanup())
    try:
        yield
    finally:
        worker.cancel()
        with suppress(asyncio.CancelledError):
            await worker


app = FastAPI(docs_url=None, redoc_url=None, lifespan=lifespan)
api = APIRouter(prefix="/api/v1")
db = os.getenv("DATABASE_PATH", "demo.sqlite")
artifact = Path("local.joblib")
models = joblib.load(artifact) if artifact.exists() else None


def migrate():
    Path(db).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db) as con:
        con.executescript(Path("migrations/001.sql").read_text())
        con.executescript(Path("migrations/002.sql").read_text())


migrate()


def check(
    ok,
    status=409,
    msg="This action is unavailable. Refresh and check the current case.",
):
    if not ok:
        raise HTTPException(status, msg)


def ready():
    check(
        models and artifact.exists(),
        503,
        "Local model unavailable. Run setup and restart.",
    )


@app.exception_handler(HTTPException)
@app.exception_handler(RequestValidationError)
async def error(req, e):
    status = getattr(e, "status_code", 422)
    return JSONResponse(
        dict(
            code=str(status),
            message=getattr(e, "detail", "Check the request fields."),
            field=None,
            retryable=status >= 500,
        ),
        status,
    )


def allowed_hosts():
    hosts = {"localhost", "127.0.0.1", "testserver"}
    for raw in (
        os.getenv("ALLOWED_HOSTS", ""),
        os.getenv("RENDER_EXTERNAL_HOSTNAME", ""),
    ):
        hosts.update(h.strip().lower() for h in raw.split(",") if h.strip())
    return hosts


def allowed_origins(req: Request):
    origins = {str(req.base_url).rstrip("/")}
    for raw in (
        os.getenv("PUBLIC_ORIGIN", ""),
        os.getenv("RENDER_EXTERNAL_URL", ""),
    ):
        origins.update(o.strip().rstrip("/") for o in raw.split(",") if o.strip())
    return origins


@app.middleware("http")
async def local(req, call):
    is_health = req.method == "GET" and req.url.path == "/api/v1/health"
    host = (req.url.hostname or "").lower()
    if not is_health and (
        host not in allowed_hosts()
        or (
            req.method != "GET"
            and req.headers.get("origin") not in allowed_origins(req)
        )
    ):
        return await error(req, HTTPException(403, "Origin or host not allowed."))
    if int(req.headers.get("content-length", 0)) > 5242880 + 16384:
        return await error(req, HTTPException(413, "Maximum 5 MiB."))
    res = await call(req)
    res.headers["Cache-Control"] = "no-store"
    return res


def session(request: Request, response: Response):
    con = sqlite3.connect(db, check_same_thread=False)
    try:
        con.execute("PRAGMA foreign_keys=ON")
        if request.method != "GET" or request.url.path.endswith("/catalog"):
            con.execute("BEGIN IMMEDIATE")
            con.execute("DELETE FROM sessions WHERE expires<=?", (time.time(),))
        digest = lambda s: hashlib.sha256(s.encode()).hexdigest()
        owner = digest(request.cookies.get("passport", ""))
        if not con.execute(
            "SELECT 1 FROM sessions WHERE owner=? AND expires>?", (owner, time.time())
        ).fetchone():
            check(request.url.path.endswith("/catalog"), 404, "Open the demo again.")
            token = secrets.token_urlsafe()
            owner = digest(token)
            secure_cookie = (
                os.getenv("SECURE_COOKIES", "").lower() == "true"
                or os.getenv("RENDER_EXTERNAL_URL", "").startswith("https://")
                or request.url.scheme == "https"
            )
            response.set_cookie(
                "passport",
                token,
                httponly=True,
                samesite="strict",
                secure=secure_cookie,
                max_age=86400,
            )
            con.execute(
                "INSERT INTO sessions VALUES(?,?,?)", (owner, time.time() + 86400, "[]")
            )
        yield con, owner
        con.commit()
    finally:
        con.close()


S = Depends(session)


@api.get("/health")
def health():
    ready()
    with sqlite3.connect(db) as con:
        check(con.execute("PRAGMA user_version").fetchone()[0] == 1, 503)
    check(
        all(
            Path(f"fixtures/{n}/{s}.{t}").exists()
            for n in range(6)
            for s in model.required
            if s != "unknown"
            for t in ["txt", "pdf"]
        ),
        503,
    )
    return dict(
        model=True,
        database=True,
        migration=1,
        fixtures=True,
        voice=voice.enabled(),
        callback=voice.callback_enabled(),
    )


@api.get("/catalog")
def catalog(s=S):
    return dict(
        institutions=directory,
        otherInstitutions={
            "PORT": "Portal Demo University",
            "UNKNOWN": "University not listed",
        },
        ruleVersion=RULE_VERSION,
        samples=samples,
        funding=["self", "loan"],
        maxBytes=5242880,
        maxPages=5,
        consentVersion="v1",
        clock="1 Mar 2027 10:00 IST + elapsed",
    )


@api.get("/samples/{sample}/{slot}")
def sample(sample: int, slot: Slot, format: Literal["pdf", "txt"] = "pdf"):
    check(0 <= sample < 6, 404)
    return FileResponse(
        f"fixtures/{sample}/{slot}.{format}", filename=f"{sample}-{slot}.{format}"
    )


class Body(BaseModel, extra="forbid"):
    pass


RULE_VERSION = "channel-v1"


class Eligibility(Body):
    institutionId: str
    funding: Literal["self", "loan"]


class Decision(BaseModel):
    status: Literal["ALLOWED", "REFERRED", "UNSUPPORTED"]
    ruleVersion: str = RULE_VERSION
    reason: str
    nextAction: str


def channel(institution: str) -> Decision:
    if institution == "PORT":
        return Decision(
            status="REFERRED",
            reason="Portal Demo University requires its own payment portal.",
            nextAction="In the simulated student portal, open Fees, select your term and follow the university's payment instructions.",
        )
    if institution not in directory:
        return Decision(
            status="UNSUPPORTED",
            reason="We cannot confirm a bank route for this university.",
            nextAction="Confirm payment instructions with the university through its official channel before sharing files.",
        )
    return Decision(
        status="ALLOWED",
        reason="The university accepts a bank route.",
        nextAction="Review document consent before continuing.",
    )


@api.post("/eligibility")
def eligibility(b: Eligibility, s=S) -> Decision:
    return channel(b.institutionId)


def require_bank_route(institution):
    decision = channel(institution)
    check(decision.status == "ALLOWED", 409, decision.nextAction)


class Setup(Body):
    institutionId: Institution
    payerRole: Literal["student", "parent"]
    funding: Literal["self", "loan"]


class Create(Setup):
    consent: Literal[True]
    consentVersion: Literal["v1"]


class Revision(Body):
    inputRevision: int


class Quotes(Body):
    analysisId: str


class Select(Body):
    quoteId: str


class Submit(Select, Revision):
    acknowledged: Literal[True]


class Voice(Revision):
    language: voice.Language
    retentionReviewed: Literal[True]
    voiceConsent: Literal[True]


class Callback(Revision):
    language: voice.Language
    number: str = Field(pattern=r"^\+[1-9][0-9]{7,14}$", repr=False)
    requestId: UUID4
    retentionReviewed: Literal[True]
    ownNumberConsent: Literal[True]


def draft(c):
    c.update(
        inputRevision=c["inputRevision"] + 1,
        state="DRAFT",
        analysisId=None,
        findings=[],
        values={},
        quotes=[],
        selected=None,
        excluded=[],
        expected="",
    )


def output(c):
    return JSONResponse(
        dict(
            {k: v for k, v in c.items() if k != "history"},
            clock=now(c["origin"]).timestamp(),
        ),
        headers={"ETag": f'"{c["rowVersion"]}"'},
    )


def save(s, c, event, status=200):
    c["rowVersion"] += 1
    c["events"].append(
        dict(
            event=event,
            revision=c["inputRevision"],
            at=now(c["origin"]).isoformat(),
            codes=" ".join(f["code"] for f in c["findings"]),
        )
    )
    s[0].execute(
        "INSERT INTO cases VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET data=excluded.data",
        (c["id"], s[1], json.dumps(c)),
    )
    res = output(c)
    res.status_code = status
    return res


def get(id: str, request: Request, s=S):
    row = (
        s[0]
        .execute("SELECT data FROM cases WHERE id=? AND owner=?", (id, s[1]))
        .fetchone()
    )
    check(row, 404, "Case unavailable.")
    c = json.loads(row[0])
    if (
        c["state"] != "SUBMITTED"
        and c["quotes"]
        and now(c["origin"]).timestamp() >= c["quotes"][0]["expires"]
    ):
        if not s[0].in_transaction:
            # Re-read after acquiring the write lock. A newer quote may now exist.
            s[0].execute("BEGIN IMMEDIATE")
            return get(id, request, s)
        c.update(state="READY", quotes=[], selected=None)
        save(s, c, "EXPIRED")
        # Commit the expiry even if this request carries the old version.
        if request.method != "GET":
            s[0].commit()
            raise HTTPException(412, "Estimate expired. Compare routes again.")
    return c


def edit(request: Request, c=Depends(get)):
    check(
        request.headers.get("if-match") == f'"{c["rowVersion"]}"',
        412,
        "Case changed. Reload the latest version.",
    )
    check(c["state"] != "SUBMITTED")
    return c


E = Depends(edit)
G = Depends(get)


@api.post("/cases", status_code=201)
def create(b: Create, s=S):
    require_bank_route(b.institutionId)
    c = dict(
        **b.model_dump(),
        id=str(uuid.uuid4()),
        origin=time.time(),
        inputRevision=0,
        rowVersion=0,
        events=[],
        documents={},
        history=[],
    )
    draft(c)
    return save(s, c, "CREATED", 201)


@api.get("/cases")
def history(s=S):
    return [
        {
            k: v
            for k, v in json.loads(r[0]).items()
            if k in ("id", "institutionId", "rowVersion", "state", "events")
        }
        for r in s[0].execute(
            "SELECT data FROM cases WHERE owner=? ORDER BY rowid DESC", (s[1],)
        )
    ]


P = "/cases/{id}"


@api.get(P)
def detail(c=G):
    return output(c)


@api.patch(P)
def setup(b: Setup, c=E, s=S):
    require_bank_route(b.institutionId)
    c.update(b.model_dump())
    if c["funding"] == "self":
        c["documents"].pop("loan", None)
    draft(c)
    return save(s, c, "SETUP")


@api.delete(P)
def delete(request: Request, confirm: bool, c=G, s=S):
    check(confirm)
    check(request.headers.get("if-match") == f'"{c["rowVersion"]}"', 412)
    s[0].execute("DELETE FROM cases WHERE id=?", (c["id"],))
    return Response(status_code=204)


@api.put(P + "/documents/{slot}")
def upload(request: Request, slot: Slot, file: UploadFile, c=E, s=S):
    require_bank_route(c["institutionId"])
    ready()
    check(slot != "loan" or c["funding"] == "loan")
    # Parsing is isolated and may take seconds. Never hold a writer lock here.
    s[0].commit()
    data = file.file.read(5242881)
    check(len(data) <= 5242880, 413, "Maximum 5 MiB.")
    pdf = file.filename.lower().endswith(".pdf")
    check(
        (pdf and file.content_type == "application/pdf")
        or (
            file.filename.lower().endswith(".txt")
            and file.content_type == "text/plain"
            and not data.startswith(b"%PDF-")
        ),
        415,
        "Choose PDF or TXT.",
    )
    msg = "Use readable UTF-8 text or a selectable, unencrypted PDF up to 5 pages and 50,000 characters."
    check(not pdf or data.startswith(b"%PDF-"), 422, msg)
    try:
        p = subprocess.run(
            [sys.executable, "api/parse.py"],
            input=data,
            capture_output=True,
            timeout=5,
            check=True,
        )
        pages = json.loads(p.stdout)
    except (subprocess.SubprocessError, ValueError):
        raise HTTPException(422, msg)
    text = "\n".join(pages)
    check(
        "SAMPLE" in text
        and not re.search(
            r"(?i)\b[A-Z]{2}\d{2}[A-Z0-9 ]{10,}|\d(?:[ -]?\d){9,}\b|[A-Z]{5}\d{4}[A-Z]|\x00|account number|passport number",
            text,
        ),
        422,
        "Use fictional SAMPLE documents only. Remove bank and identity details.",
    )
    check(
        max(map(len, text.splitlines())) <= 150 and len(text.splitlines()) <= 150,
        422,
        "Use shorter sample lines.",
    )
    doc = model.infer(models, pages)
    doc["fields"] = [f for f in doc["fields"] if f["field"] != "other"]
    s[0].execute("BEGIN IMMEDIATE")
    check(
        s[0]
        .execute(
            "SELECT 1 FROM sessions WHERE owner=? AND expires>?", (s[1], time.time())
        )
        .fetchone(),
        404,
        "Session expired.",
    )
    c = edit(request, get(c["id"], request, s))
    draft(c)
    c["documents"][slot] = dict(
        **doc,
        revision=c["inputRevision"],
        media=file.content_type,
        hash=hashlib.sha256(data).hexdigest(),
    )
    return save(s, c, "ADDED " + slot)


@api.delete(P + "/documents/{slot}")
def remove(slot: Slot, c=E, s=S):
    c["documents"].pop(slot, None)
    draft(c)
    return save(s, c, "REMOVED " + slot)


@api.post(P + "/analyze")
def analyze(b: Revision, c=E, s=S):
    ready()
    check(c["inputRevision"] == b.inputRevision)
    c.update(quotes=[], selected=None, excluded=[])
    rules.analyze(c)
    c["history"].append(
        {
            k: c[k]
            for k in ["inputRevision", "findings", "documents", "state", "analysisId"]
        }
    )
    return save(s, c, c["state"])


@api.post(P + "/quotes")
def quotes(b: Quotes, c=E, s=S):
    require_bank_route(c["institutionId"])
    ready()
    check(
        c["state"] in ("READY", "QUOTED", "SELECTED")
        and b.analysisId == c["analysisId"]
    )
    rules.quote(c)
    return save(s, c, c["state"])


def valid(c, id):
    ready()
    q = next((q for q in c["quotes"] if q["id"] == id), None)
    check(
        q
        and q["expires"] > now(c["origin"]).timestamp()
        and rules.eligible(c, q["hours"])
    )
    return q


@api.put(P + "/selection")
def select(b: Select, c=E, s=S):
    c.update(selected=valid(c, b.quoteId), state="SELECTED")
    return save(s, c, "SELECTED")


@api.post(P + "/submissions", status_code=201)
def submit(b: Submit, request: Request, c=G, s=S):
    con, owner = s
    key = request.headers.get("idempotency-key")
    check(key and len(key) <= 128)
    row = con.execute(
        "SELECT id,body,snapshot FROM submissions WHERE owner=? AND key=?", (owner, key)
    ).fetchone()
    if row:
        check(row[:2] == (c["id"], b.model_dump_json()))
        return JSONResponse(
            json.loads(row[2]), 201, headers={"ETag": f'"{c["rowVersion"]}"'}
        )
    edit(request, c)
    require_bank_route(c["institutionId"])
    check(
        c["state"] == "SELECTED"
        and c["inputRevision"] == b.inputRevision
        and c["selected"] == valid(c, b.quoteId)
    )
    c.update(state="SUBMITTED", packetId=str(uuid.uuid4()))
    res = save(s, c, "SUBMITTED", 201)
    con.execute(
        "INSERT INTO submissions VALUES(?,?,?,?,?)",
        (c["id"], owner, key, b.model_dump_json(), res.body.decode()),
    )
    return res


@api.get(P + "/packet.pdf")
def download(c=G):
    check(c["state"] == "SUBMITTED")
    return Response(packet.export(c), media_type="application/pdf")


@api.post(P + "/voice-session")
def start(b: Voice, c=E, s=S):
    check(c["analysisId"] and b.inputRevision == c["inputRevision"])
    check(voice.enabled(), 503, "Voice unavailable. Use Text guide.")
    con, owner = s
    starts = [
        t
        for t in json.loads(
            con.execute(
                "SELECT starts FROM sessions WHERE owner=?", (owner,)
            ).fetchone()[0]
        )
        if t > time.time() - 600
    ]
    check(len(starts) < 3, 429)
    con.execute(
        "UPDATE sessions SET starts=? WHERE owner=?",
        (json.dumps(starts + [time.time()]), owner),
    )
    con.commit()
    try:
        return {"ws_url": voice.create(c, b.language)}
    except Exception:
        raise HTTPException(503, "Use Text guide.")


@api.post(P + "/callback", status_code=202)
def callback(b: Callback, c=E, s=S):
    check(c["analysisId"] and b.inputRevision == c["inputRevision"])
    check(
        voice.callback_enabled(),
        503,
        "Phone calls are unavailable. Use the text guide.",
    )
    check(voice.mobile(b.number), 422, "Enter a valid mobile number with country code.")
    con, owner = s
    stamp = time.time()
    # BEGIN IMMEDIATE is held until the reservation is durable. A lost response
    # cannot cause a second dial on replay, even after the short cooldown.
    check(
        not con.execute(
            "SELECT 1 FROM callback_attempts WHERE token=?", (str(b.requestId),)
        ).fetchone(),
        409,
        "This callback was already requested. Check your phone.",
    )
    count, last = con.execute(
        "SELECT COUNT(*), MAX(started) FROM callback_attempts WHERE started>?",
        (stamp - 600,),
    ).fetchone()
    check(
        count < 3 and (last is None or stamp - last >= 60),
        429,
        "Wait at least one minute between requests. Maximum three calls per ten minutes.",
    )
    con.execute(
        "INSERT INTO callback_attempts VALUES(?,?,?)", (str(b.requestId), owner, stamp)
    )
    con.commit()
    try:
        phrase = voice.dispatch(c, b.language, b.number)
    except Exception:
        raise HTTPException(
            502, "Call unconfirmed. Check your phone before making a new request."
        ) from None
    return {"status": "dispatched", "phrase": phrase}


app.include_router(api)
app.mount("/", StaticFiles(directory="web/dist", html=True, check_dir=False))
