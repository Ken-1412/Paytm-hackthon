"""Local standalone widget rehearsal. Run separately from the case application."""

import os
import re

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

load_dotenv()
app = FastAPI(openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])

PAGE = """<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tara | Passport voice demo</title>
<style>
body{margin:0;background:#eff8fc;color:#052858;font:18px/1.55 system-ui}
main{max-width:32rem;margin:9vh auto;padding:2rem}
small{color:#00678b;font-weight:bold;letter-spacing:.12em}
h1{line-height:1.15;font-size:2.4rem}
label{display:block;margin:1.5rem 0}
button{background:#062e67;color:white;border:0;border-radius:12px;padding:1rem;font:inherit;cursor:pointer}
button:disabled{opacity:.5;cursor:default} a{color:#005381}
</style>
<main><small>PASSPORT / STANDALONE DEMO</small>
<h1>Talk to Tara</h1>
<p>Try asking how to format an Alpine payment reference. This widget has no access to your current case. Use fictional details only.</p>
<label><input type="checkbox" id="consent"> I agree to load OmniDimension. It may process and retain my messages and microphone audio under its settings.</label>
<button id="start" disabled>Load voice widget</button>
<p role="status" id="status"></p>
<a href="/">Unload widget and reset</a>
</main>
<script>
const consent = document.querySelector("#consent"), start = document.querySelector("#start");
const message = document.querySelector("#status");
consent.onchange = () => start.disabled = !consent.checked;
start.onclick = () => {
  if (!consent.checked || start.disabled) return;
  consent.disabled = start.disabled = true;
  message.textContent = "Loading OmniDimension...";
  const script = document.createElement("script");
  script.id = "omnidimension-web-widget";
  script.async = true;
  script.src = "https://omnidim.io/web_widget.js?secret_key=__KEY__";
  const timer = setTimeout(() => message.textContent = "Still waiting. Check your browser connection or reset the widget.", 12000);
  script.onload = () => {
    clearTimeout(timer);
    message.textContent = "Script loaded. Open the floating widget when it appears. Close this tab to end the demo.";
  };
  script.onerror = () => {
    clearTimeout(timer);
    message.textContent = "Widget could not load. Check your network and browser content settings, then reset.";
  };
  document.body.appendChild(script);
};
</script></html>"""


@app.get("/")
def widget():
    key = os.getenv("OMNIDIM_WIDGET_KEY", "")
    if not re.fullmatch(r"[a-zA-Z0-9_-]{16,128}", key) or key == os.getenv(
        "OMNIDIM_API_KEY"
    ):
        return HTMLResponse("Configure a dedicated widget embed key.", status_code=503)
    return HTMLResponse(
        PAGE.replace("__KEY__", key),
        headers={
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer",
            "X-Frame-Options": "DENY",
        },
    )
