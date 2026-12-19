"""Read-only OmniDimension checks. Never print keys or provider response bodies."""

import os

import httpx
from dotenv import load_dotenv


def verify(client, env):
    key = env.get("OMNIDIM_API_KEY", "")
    if (
        not key
        or key == env.get("OMNIDIM_WIDGET_KEY")
        or not key.isascii()
        or not key.isprintable()
    ):
        print("Set a dedicated OMNIDIM_API_KEY in .env")
        return False
    passed = True
    for label, field in (
        ("Balance", None),
        ("Web agent", "OMNIDIM_AGENT_ID"),
        ("Callback agent", "OMNIDIM_CALLBACK_AGENT_ID"),
    ):
        url = "https://backend.omnidim.io/api/v1/account/balance"
        if field:
            agent = env.get(field, "")
            if not agent.isdigit():
                print(label, "missing numeric ID")
                passed = False
                continue
            url = "https://omnidim.io/api/v1/agents/" + agent
        try:
            response = client.get(
                url, headers={"Authorization": "Bearer " + key.strip()}
            )
            if response.status_code != 200:
                print(
                    label,
                    response.status_code,
                    {
                        401: "authentication rejected",
                        403: "access denied",
                        404: "resource not found",
                        429: "rate limited",
                    }.get(response.status_code, "check provider status"),
                )
                passed = False
                continue
            data = response.json()
            if field:
                if str(data.get("id")) != agent:
                    raise ValueError
                print(label, "verified")
            else:
                if data.get("success") is not True:
                    raise ValueError
                minutes = data.get("estimated_minutes_remaining")
                available = data.get("concurrency", {}).get("available")
                print(
                    "Authenticated. Estimated minutes:",
                    minutes,
                    "Available concurrent slots:",
                    available,
                )
                if minutes == 0 or available == 0:
                    passed = False
        except httpx.RequestError as exc:
            print(
                label,
                type(exc).__name__,
                "No authentication result. Check network or proxy.",
            )
            passed = False
        except (ValueError, AttributeError):
            print(label, "unexpected response")
            passed = False
    return passed


if __name__ == "__main__":
    load_dotenv()
    with httpx.Client(timeout=6) as client:
        raise SystemExit(0 if verify(client, os.environ) else 1)
