"""Explicit opt-in registration for a separately hosted tuition guide."""

import argparse
import os
from urllib.parse import urlsplit

import httpx

from .tuition_tool import PATH, answers

BASE = "https://omnidim.io/api/v1"


def register(client, url, agent, token, existing=None):
    parsed = urlsplit(url)
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username
        or parsed.query
        or parsed.fragment
        or parsed.path != PATH
    ):
        raise ValueError("Use the public HTTPS tool URL ending in " + PATH)
    if not agent.isdecimal() or len(token) < 32:
        raise ValueError("Check the agent ID and dedicated tool token")
    client.get(f"{BASE}/agents/{agent}").raise_for_status()
    if existing is None:
        payload = {
            "name": "Passport tuition guide",
            "description": "General synthetic tuition guidance only. Never send personal details or infer case status, approval or live prices.",
            "url": url,
            "method": "GET",
            "headers": [{"key": "Authorization", "value": "Bearer " + token}],
            "query_params": [
                {
                    "key": "topic",
                    "type": "string",
                    "required": True,
                    "isLLMGenerated": True,
                    "description": "Choose exactly one: "
                    + ", ".join(answers)
                    + ". ALP means Alpine, NEK means Neckar, PORT means Portal Demo University.",
                }
            ],
        }
        data = (
            client.post(BASE + "/integrations/custom-api", json=payload)
            .raise_for_status()
            .json()
        )
        if data.get("success") is not True:
            raise ValueError("Creation not confirmed")
        existing = int(data["integration_id"])
        print("Created integration ID", existing, flush=True)
    response = client.post(
        f"{BASE}/agents/{agent}/integrations", json={"integration_id": existing}
    )
    response.raise_for_status()
    if response.content and response.json().get("success") is False:
        raise ValueError("Attachment failed")
    return existing


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--existing", type=int)
    args = parser.parse_args()
    try:
        with httpx.Client(
            headers={"Authorization": "Bearer " + os.environ["OMNIDIM_API_KEY"]},
            timeout=10,
        ) as client:
            print(
                "Attached integration",
                register(
                    client,
                    args.url,
                    os.environ["OMNIDIM_AGENT_ID"],
                    os.environ["PASSPORT_TOOL_TOKEN"],
                    args.existing,
                ),
            )
    except httpx.HTTPStatusError as exc:
        raise SystemExit(
            f"OmniDimension returned HTTP {exc.response.status_code}"
        ) from None
    except (httpx.RequestError, KeyError, ValueError, TypeError):
        raise SystemExit(
            "Check configuration, network and dashboard integration status before retrying."
        ) from None
