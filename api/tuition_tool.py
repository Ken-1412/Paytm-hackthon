"""Optional standalone OmniDimension tool. No access to Passport case routes."""

import os
import secrets
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

from .catalog import directory

load_dotenv()
app = FastAPI(openapi_url=None)
PATH = "/v1/tuition-guide"
answers = {
    "ALP": "Alpine requires student ID, given name, family name, then term. Keep leading zeros.",
    "NEK": "Neckar requires term, student ID, family name followed by a comma, then given name.",
    "PORT": "Use Portal Demo University's simulated student portal. Open Fees and select the term. No bank route is available.",
    "unknown": "Confirm payment instructions through the university's official channel.",
    "documents": "Use a synthetic offer and fee notice. For an education loan, also include a matching lender letter. Never share real files.",
    "quotes": "Compare the displayed INR subtotals including fees and check the maximum bank credit times. Use only current estimates on screen. No payment is made.",
}


class Question(BaseModel, extra="forbid"):
    topic: Literal["ALP", "NEK", "PORT", "unknown", "documents", "quotes"]


@app.get(PATH)
@app.post(PATH)
async def guide(request: Request):
    token = os.getenv("PASSPORT_TOOL_TOKEN", "")
    if len(token) < 32:
        raise HTTPException(503, "Tool disabled")
    if not secrets.compare_digest(
        request.headers.get("authorization", "").encode(), f"Bearer {token}".encode()
    ):
        raise HTTPException(401, "Unauthorized")
    if request.method == "GET":
        params = request.query_params.multi_items()
        if len(params) != 1 or params[0][0] != "topic" or params[0][1] not in answers:
            raise HTTPException(422, "Expected one supported topic")
        return guidance(params[0][1])
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > 1024:
            raise HTTPException(413, "Request too large")
        body.extend(chunk)
    try:
        topic = Question.model_validate_json(body).topic
    except ValueError:
        raise HTTPException(422, "Expected one supported topic") from None
    return guidance(topic)


def guidance(topic: str):
    result = {"answer": answers[topic], "scope": "general_demo_guidance"}
    if topic in directory:
        result["referenceFormat"] = directory[topic][2]
    return result
