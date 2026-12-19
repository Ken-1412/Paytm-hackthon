# Paytm Passport

Local hackathon prototype for fictional India-to-Germany tuition cases. Demo data. No money moves. Never upload personal documents. The SAMPLE marker and pattern filters are safeguards and cannot establish that a document is synthetic.

## Run on Windows

Tested with Python 3.13.3, Node 22.19.0 and npm 10.9.3. Run from this folder in PowerShell. Stop the running demo before reinstalling.

```powershell
npm.cmd run setup
npm.cmd run demo
```

Open [Passport](http://127.0.0.1:8040). Setup installs locked packages, generates the fixtures and local model, regenerates OpenAPI request types, and builds the client. Dependency installation requires network access. The demo uses SQLite and local assets after setup. Only voice needs a provider. Load only the model built locally by setup. Never replace a joblib artifact with an untrusted download.

## Rehearse

1. Choose **Try a sample** and keep **Wrong reference**. Consent and continue. Expand both documents to see the extracted lines.
2. Choose **Check documents**. The fee notice has the term first. Open the expected reference to see the directory order. Ask Tara for help.
3. Choose **Replace fee notice** and **Use corrected sample**. Check that the original offer remains. History shows the previous C05 block.
4. Compare Cedar and Kite, select one, acknowledge the details and submit for demo review. Download both pages and reopen from History.
5. To test a new input, choose **Corrected invoice** and download the editable fee notice on Documents. Change 4412 to 4413 in UTF-8 text, rename the file and replace the notice. Expect C04.

The clock advances from 1 March 2027 at 10:00 IST. Estimates last ten minutes. Rates, hours and contacts come from fictional demo terms. No eligibility, tax, authentication or bank decision is provided.

## Storage

The local server binds to loopback. Session cookies expire in 24 hours. Expired sessions are purged on use and every minute while running, including startup. SQLite stores session hashes, cases with nested versioned evidence, analyses, quotes and event history, and separate submission snapshots. The read-only directory and route terms are Python constants in api/catalog.py. No raw upload is kept by the application. Downloaded files remain on the user’s device.

Delete individual cases in History. To clear all local cases, stop the server, run `npm.cmd run reset:demo` and type RESET. The command only clears the demo database records. It cannot remove exported files or any provider data.

## Voice

Read sections 13–14 in Paytm_Passport_PRD.md. Configure the bilingual agent, dynamic variables, reviewed prompt, retention settings and disabled agent actions there. Copy .env.example to .env if absent. Set OMNIDIM_API_KEY, numeric OMNIDIM_AGENT_ID and VOICE_ENABLED=true on the server and restart. Never put keys in client code, tickets or chat.

The presenter chooses a language and consents before each microphone start. A real session may spend credits. Use fictional questions only. V01–V03 require a human rehearsal with the reviewed agent. Record date, version, language, first reply time, result and observed credits without speaker data. Automated checks intercept or block provider requests.

### Request a phone callback

The optional callback extends the original browser-only demo. Set OMNIDIM_CALLBACK_AGENT_ID to the separate outgoing Tara agent ID alongside the voice settings. Leave it empty to disable callbacks. Keep the app on loopback. The number ownership checkbox is a declaration and does not verify ownership.

After checking the documents, open **Talk to Tara**, choose an opening language, then **Call my phone**. Enter only your own mobile number. Ten digits default to India. Use international + format elsewhere. Review the masked destination, provider retention settings and consent before choosing **Call me now**. This requests one real call and can use credits. The greeting phrase is a cue, never an authentication factor. End the call on your phone. Closing the browser does not cancel a dispatched call.

The [OmniDimension dispatch endpoint](https://docs.omnidim.io/docs/api-reference/calls/dispatchCall) receives the number, language, greeting phrase and a fictional case summary at request time. The app uses the platform default caller number. Availability depends on provider routing and account permissions. Dispatch acceptance does not establish that the phone rang. Passport stores a request token, session association and timestamp for duplicate protection. The number is transient in Passport and may be retained by the provider. Requests are limited across the demo to one per minute and three per ten minutes. A timeout consumes an attempt and never triggers an automatic retry.

## Checks

```powershell
npm.cmd test -- -s
# With the demo running and Chrome installed
node tests/browser.mjs
```

The API suite uses temporary databases. It exercises the T01–T12 scenarios, malformed and edited documents, conflicts, quote windows, retry and session controls, missing model, PDF text, and mocked voice success, timeout, credential rejection and rate limit. The timed loop measures 20 pairs of PDF uploads plus analysis. Browser tests block external requests and voice session creation, exercise repair through PDF export and reload, and check horizontal overflow at 360 × 800, 390 × 844, 800 × 1340 and 1440 × 900. The 390 px run simulates a denied microphone. Screenshots go to tests.

## Model scope

Run `.venv/Scripts/python.exe api/model.py` with the server stopped to retrain. The deterministic generator combines three separators with four wrapping offsets and randomized bilingual ordering. Families 0–7 train, 8–9 validate and 10–11 evaluate. The two classifiers use the document heading and masked field labels. The field score threshold is 0.85 with a 0.15 margin. Original text supplies values. Code performs normalization, amount arithmetic and checks.

The evaluation counts exact label and raw value recovery, including distractors. The baseline matches only the first configured label for each class. The synthetic splits share vocabulary. These measures do not establish generalization to new labels, normalized accuracy on real layouts or safety on arbitrary documents. Use the generated formats with a standalone title, labelled lines and explicit EUR amounts. No OCR. Normalized values and rejection paths are exercised separately by API tests. The client uses generated request types and hand-authored response types.

The release rehearsal is incomplete until live voice passes. Automated browser checks do not certify accessibility or cover every provider disconnect, cross-tab or device scenario.

## Additional regression checks

The browser suite now exercises two tabs in the same session. A selection made in one tab appears in the other. Removing the notice invalidates the review in both. At 390 px, axe checks the landing, setup, documents, blocked, guide, comparison, review and record screens. To test a second server, set `$env:PASSPORT_PORT = "8041"` before running `node tests/browser.mjs`. Voice availability is mocked in the browser tests and session creation is blocked.

Run `npm.cmd test -- -s -k normalized` for the independent normalization test. It covers both institutions, six separator layouts, German dates, 240 expected fields and 48 deliberately conflicting rows. The cases are synthetic variants of the supplied documents. This check measures consistency across those layouts only.

### Design and engineering references

- [W3C focus visibility](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html) and [status messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) informed keyboard spacing and announcements.
- [MDN Broadcast Channel](https://developer.mozilla.org/en-US/docs/Web/API/Broadcast_Channel_API) informed the same-origin change signals. Each receiving tab fetches its own case view.
- [SQLite transactions](https://www.sqlite.org/lang_transaction.html) informed the shorter upload transaction and version recheck.
- [pypdf extraction](https://pypdf.readthedocs.io/en/stable/user/extract-text.html) informed incremental page checks. The text budget and process timeout do not impose a hard memory ceiling on individual PDF streams.
- [OmniDimension session languages](https://docs.omnidim.io/docs/agent/voice-and-models/per-call-languages) informed the language order. Account settings and live speech require separate verification.

## Optional OmniDimension Custom API

Disabled by default. This is a separate experimental integration outside the tools-disabled P0 demo. It answers general questions about reference formats, portal guidance, files and quote interpretation. Case facts still come from the consented web session. This tool does not start voice sessions or resolve blocked outbound networking.

1. Generate a dedicated random secret (for example with Python secrets.token_urlsafe(32)). Set PASSPORT_TOOL_TOKEN in the private registration environment and the standalone service environment. Never reuse the provider key.
2. Run locally with `.venv\Scripts\python.exe -m uvicorn api.tuition_tool:app --host 127.0.0.1 --port 8042 --no-access-log`. For live use host only this separate service behind HTTPS, with request limits and no body/header logging. Give that host only the tool token, api/__init__.py, api/catalog.py, api/tuition_tool.py and required packages. Do not expose port 8040, the demo .env or the database.
3. From a network that can reach OmniDimension, verify OMNIDIM_AGENT_ID is the intended test agent. Run the following once with your actual public URL. This creates and attaches a tool to that agent using OMNIDIM_API_KEY.

~~~powershell
.venv\Scripts\python.exe -m api.register_tool https://your-host.example/v1/tuition-guide
~~~

If creation succeeds but attachment fails, verify dashboard state and append --existing ID to retry attachment only. Use GET with one required AI-generated string query parameter named topic. Keep Pass call metadata off. For older POST registrations disable metadata in Config before testing or migrate to GET. In the integration Test tab set topic to ALP (GET /v1/tuition-guide?topic=ALP) and check for student ID first. NEK should return term first. Other topics are PORT, unknown, documents and quotes. Instruct Tara to send only the topic, use the answer as general guidance, and fall back to local text on failure. Detach the tool in the agent Integrations tab to restore the default.

## Standalone OmniDimension widget

Set OMNIDIM_WIDGET_KEY in .env to the browser embed value only. It is visible to page visitors. Run separately with:

~~~powershell
.venv\Scripts\python.exe -m uvicorn api.widget:app --host 127.0.0.1 --port 8043 --no-access-log
~~~

Open http://localhost:8043 while using 127.0.0.1 for Passport. Consent and load the widget. This tests the browser embed independently of the server API key and custom tools. Close the tab to stop. Do not expose the widget server publicly.

## Tara language switching

Passport sends 27 requested languages on both web sessions and callbacks, with the chosen opening language first. During a call, speak another supported language or ask Tara to switch. Passport imposes no switch count. Text help remains English or Hindi. The standalone widget uses its own dashboard settings.

On both OmniDimension agents, select a multilingual voice, Soniox transcription and a dynamic welcome. Remove any prompt restriction to English and Hindi. Suggested instruction for the agent:

> Follow the caller's most recent explicit language preference or clear language change. Switch as often as requested without restarting or repeating the greeting. Preserve amounts, names and identifiers. If unsure, ask which language they prefer. Keep all existing privacy and payment restrictions.

The provider may ignore unsupported language names. Soniox has limited Odia detection. Rehearse English to Hindi to Tamil and back to English with the configured voice before relying on live switching. See https://docs.omnidim.io/docs/agent/voice-and-models/per-call-languages
