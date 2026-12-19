# Paytm Passport
## 01. Product requirements for development

**Version 2.0 | 19 December 2026 | Zenith Coders | Ketan Singh and Shubham Singh**

Help an Indian family prepare a German tuition transfer. Show whether the university permits the route, which details need correcting, and how much each eligible option costs for the same euro credit. The family has the final say.

> The release ends at “Submitted for simulated review”. Display “Demo data. No money moves.” on every screen and export. Use fictional people, institutions, recipients, rates and files.

### The problem to demonstrate

Aanya Rao owes €6,000. The fee notice contains the correct student ID, but Alpine Demo University needs it first. Her parent asks why this matters. The app points to the exact line, explains the fix in Hindi or English, rechecks the replacement and compares two time limits. A reviewer can trace every decision.

### What to deliver

| Priority | Deliverable | Evidence of completion |
| --- | --- | --- |
| P0 · Demo | Mobile-first website with eligibility screening, real extraction from synthetic files, validation, repair, comparison, confirmation, history and PDF. | A fresh file edit changes the verdict. Reload restores the latest case. The complete preparation flow works offline after setup. |
| P0 · Tara | Text guidance and a consent-based OmniDimension web conversation in Hindi and English. | Demonstrate live voice separately. Without voice, the same facts remain available as text. |
| P1 · Pilot | Reviewer outcomes, consented research measurements, manual baseline, cost reporting and a stop decision. | Pilot approval, environment and partner agreement precede recruitment. |
| Future | A partner may review and execute. A university may confirm credit later. | Separate launch decision. Omit live bank, campus and payout integrations from P0. |

### How to use this document

Sections 02–06 define the experience and decisions. Sections 07–11 specify the model, storage, API, voice and review packet. Sections 12–13 define pilot and business measures. Sections 14–16 cover tests, delivery order, rehearsal and references.

**Source of truth.** This is an independent hackathon concept. The supplied business case governs the customer journey and trial. This PRD consolidates the previous implementation brief and adds the mandatory-channel check before upload. Where the two differ, use this release scope.

## 02. Who uses Passport and why

A household starts with one fee notice and one deadline. Give the family an answer before requesting unnecessary documents, microphone access or a route selection.

### User stories

| Actor | Job to be done | Observable outcome |
| --- | --- | --- |
| Student | “Will my university know this payment is mine?” | See the original and expected reference with leading zeros intact. Replace only the wrong file. |
| Parent or payer | “How much will leave my account, and when could the money arrive?” | Compare sample rupee subtotals, exclusions and maximum bank-credit times. Ask Tara or read the same explanation. |
| Loan-funded family | “Which extra proof will the reviewer need?” | See a lender-letter slot only when using a loan. Identify the missing or contradictory field. |
| Operations reviewer | “Can I verify the case without asking the family to type it again?” | Read a frozen packet with source locations, selected terms and repair history. No override control. |
| Product owner | “Should we expand?” | Separate referrals, eligible starts, submitted packets, reviewer outcomes and future completed transfers. |

### When Passport should step aside

If the institution requires a named portal, show official-channel guidance before accepting files. If the family prefers a cheaper bank or an existing lender workflow, allow exit. The optional exit reasons cover a required portal, price, an existing lender, an easier process, lack of trust and other reasons. Do not require a comment or contact details.

A family can already have multilingual support or a funding-specific checklist. Test the incremental benefit of showing a document conflict and its correction in the same session. Compare correction time and reviewer effort against the family’s existing method.

### Scope decisions

**P0.** One adult payer on one device. Two supported fictional institutions, a portal-only example and an unknown-institution outcome. One student, one term, one EUR invoice, INR funding and either personal savings or an education loan.

**Out of scope.** No real Paytm account, customer data, bank login, transfer, tax determination, identity verification, lender approval or automatic document rewriting. No OCR, shared family accounts, split payments, recurring debits, mobile app installation or outbound calls in this release.

> Model one payment intent per case. Changing student or term after submission starts a new case. A confirmation acknowledges the displayed demo details only.

## 03. Screens and interaction contracts

The primary path is Start → Setup → Documents → Check → Compare → Review → Record. Every decision comes from the latest server response. Never route directly to a success screen based on a sample name.

| ID and view | User action and content | Completion and recovery |
| --- | --- | --- |
| F01 Start | Show “Check your tuition payment before you send it.” Offer Try a sample, Check demo files and History. | Preserve entry source as education fees, adviser or direct. Resume only this session’s cases. |
| F02 Setup | Choose student or parent, funding and institution. Explain INR to EUR. Check whether the route is allowed before document consent. | Required portal → referral instructions. Unknown → ask the institution. Allowed → unticked consent and Continue. |
| F03 Documents | Offer, fee notice and conditional loan letter. Show size, type, source excerpt and Replace or Remove for each. | Allow a partial check. A rejected upload leaves the previous file in place and clearly identifies the rejected replacement. |
| F04 Check | List blockers, missing evidence and agreements. Each finding opens the document version, page, excerpt, rule and correction. | Put the primary fix above the fold. Recheck after replacement. Disable quotes until current checks clear. |
| F05 Compare | Show equal euro credit, rupee totals, fee breakdown, deadlines and validity. Offer text or voice help. | Sort by subtotal, then time, then provider. Never preselect. Explain exclusions. No eligible option → stop with alternatives. |
| F06 Review | Show payer role, institution, masked recipient, full reference, funding, euro breakdown, selected quote and expiry. | Require a fresh unchecked acknowledgement. Button reads “Submit for demo review”. Refresh if expired. |
| F07 Record | Show status, reference code, timeline, PDF and Start another case. | Read-only after submission. Reopen from history. Permit confirmed deletion, including the packet. |
| F08 Ask Tara | Offer questions about the current check or quote. Voice requires separate opt-in. | Close without losing progress. On microphone denial, display text and keep keyboard focus in the guide. |

### Interaction and accessibility

Use the project’s cream and navy theme, a yellow primary action and Tara’s short explanations. At 360 px, stack sources and keep actions reachable. At desktop widths, place evidence next to the decision. Test keyboard use, visible focus, 200% zoom, screen-reader status changes, reduced motion and 48 px touch targets. Pair every colour state with text.

> Avoid a false success state. On a failed request retain the previous screen, explain which operation failed and provide Retry. On stale data, reload the current case and ask the user to review changed details.

## 04. Sample documents and institution rules

Ship selectable PDFs and editable UTF-8 TXT equivalents generated from the same synthetic fixtures. Watermark every sample. The dropdown selects files to load. It cannot select the verdict.

### Versioned institution directory

| Key | Channel and recipient | Reference rule |
| --- | --- | --- |
| ALP · Alpine Demo University | Bank route allowed. ALP-DEMO-4412 | Student ID, given name, family name, term. |
| NEK · Neckar Demo University | Bank route allowed. NEK-DEMO-8821 | Term, student ID, family name with comma, given name. |
| PORT · Portal Demo University | Required institutional portal. No quote route. | Return an explanation and simulated portal instructions. No browser redirect to a real service. |
| Unknown or inactive | Unsupported. No recipient lookup by guessing. | Ask for confirmation through the institution’s official channel. |

### Canonical fixture A

| Source | Required information |
| --- | --- |
| Offer, page 1 | Aanya Rao, student ID 03124567, ALP, summer term 27S, tuition EUR 5,900.00. Store given and family names separately. |
| Fee notice, page 1 | Same student, institution and term. German labels may include Matrikelnummer and Semesterbeitrag. Tuition 5.900,00 EUR, contribution 100,00 EUR, total 6.000,00 EUR. |
| Fee notice, page 2 | Recipient ALP-DEMO-4412. Bank-credit deadline 15 March 2027 at 18:00 Europe/Berlin. Reference under Verwendungszweck. |
| Loan letter, if needed | Student ID 03124567, ALP, term 27S, lender Demo Education Finance and sanction ID LOAN-DEMO-72. |

**Original notice.** 27S 03124567 Rao, Aanya

**Required by Alpine.** 03124567 Aanya Rao 27S

Highlight the misplaced term and ID in context. Explain “Alpine needs the student number first. Request a corrected fee notice.” Do not modify the original file. For Neckar, replace the institution and recipient everywhere and accept the original semester-first reference.

### Additional fixtures

Include a changed destination ending 4413, a missing lender letter, a visibly wrong ID, contradictory totals, a scan, a corrected notice, 36-hour and 12-hour deadlines, a past deadline and a portal-only setup. Keep expected results in the test suite, separate from the client catalog.

## 05. Validation and case states

Run every applicable rule on the current input revision. Each finding carries a stable code, severity, document pointers, expected and observed values when known, and the next safe action. A failed critical comparison cannot be dismissed.

| Rule | Check and outcome |
| --- | --- |
| C00 · Channel | Screen against the server directory before upload. Mandatory portal → REFERRED. Unknown or inactive → UNSUPPORTED. Neither creates an eligible case. Recheck channel rules before quoting and submitting. |
| C01 · Evidence | Require an offer and fee notice. For loan funding require matching student, institution and term plus lender and sanction ID. Missing or unreadable evidence → NEEDS_EVIDENCE. Confirmed conflict → BLOCKED. |
| C02 · Identity | Compare student ID as a string, institution and term exactly. Normalise Unicode, case and spaces for names. Unclear spelling needs review. An explicit contradiction blocks. |
| C03 · Amount | Parse supported EUR formats into integer cents. Match tuition across files. Require tuition plus explicit contribution to equal the positive total. Reject negative components, wrong currency or mismatched amounts. Ambiguity needs evidence. |
| C04 · Recipient | Match the full token against the independent directory. On mismatch, block and ask the family to verify via the university’s official portal. A suffix is insufficient. A full match cannot prove ownership. |
| C05 · Reference | Construct the full string from the offer and directory template. Trim and collapse whitespace only. Preserve order, punctuation, case and leading zeros. A disagreement blocks. |
| C06 · Deadline | A missing or unclear deadline needs evidence. Past or current due time blocks. Filter late offers at quote, selection and submission. |
| C07 · Handoff | Require a current clean analysis, active eligible selection, matching revision, valid expiry, acknowledgement and an unused submission slot. |

### Transition rules

For an eligible case, start at DRAFT. Analysis selects BLOCKED before NEEDS_EVIDENCE before READY. Retain every finding, including lower-severity issues. A processing outage returns an error and prevents progression.

READY → QUOTED when at least one route qualifies. With zero routes retain READY and return NO_ELIGIBLE_ROUTE with a reason per route. QUOTED → SELECTED on an explicit choice. SELECTED → SUBMITTED only after C07 passes. Expiry clears open selections and returns to READY for a refreshed comparison.

Any successful evidence or setup change increments inputRevision, returns to DRAFT and cancels previous results, quotes and acknowledgement. Reanalysis invalidates old quotes even without an input change. A policy change locks affected actions pending fresh screening. SUBMITTED remains frozen until deletion.

## 06. Quote engine and deadline policy

Only quote after current checks clear. The server evaluates funding, destination, currency, remaining credit time and quote validity. Partner compensation has no influence on ordering, eligibility or badges.

### Deterministic example for €6,000

| Item | Cedar Demo Bank | Kite Demo Bank |
| --- | --- | --- |
| Interbank INR per EUR | ₹95.00 | ₹95.00 |
| Markup per EUR | ₹0.20 | ₹0.10 |
| Applied rate | ₹95.20 | ₹95.10 |
| Converted principal | ₹5,71,200 | ₹5,70,600 |
| Service plus handling | ₹500 + ₹100 | ₹1,500 + ₹200 |
| Estimated pre-tax subtotal | ₹5,71,800 | ₹5,72,300 |
| Recipient credit | €6,000 | €6,000 |
| Maximum bank-credit time | 72 hours | 24 hours |

Store EUR cents, INR paise and decimal rates. Principal in paise = round half up of EUR cents × applied INR per EUR. Add service and handling in paise once. Display quote time, expiry, sample provider, rate source, credit amount, maximum hours and support route. Label exclusions for tax, TCS and unmodelled charges.

> Kite saves ₹600 on currency conversion but adds ₹1,100 in fees. The family pays ₹500 more for a maximum credit window that is 48 hours shorter. Actual delivery can vary.

### Boundary cases

Start each standard case at 1 March 2027, 10:00 India time. Advance using elapsed server time and persist the origin across reloads. Use a controllable clock in automated tests. Store instants in UTC and display the institution’s time zone. Show that campus posting can take longer than bank credit.

A route qualifies when current time plus its maximum credit duration is at or before the deadline. At exactly 72 hours both qualify. At 36 or exactly 24 hours only Kite qualifies. At 12 hours neither qualifies. If none fit, prompt contact with the institution or bank. Do not promise an exception.

Quotes expire exactly 600 seconds after issue. The validity condition is now strictly before expiry. Re-evaluate remaining time even for an unexpired quote. If an offer drops out, clear the choice and acknowledgement. Never silently switch to another bank.

## 07. Document intelligence and evidence

The model finds the fields in unfamiliar English and German layouts. Deterministic rules decide whether the evidence agrees. Every accepted value must point back to a document span.

### Implementation baseline

For a new repository, use React, Vite and strict TypeScript with a Python 3.12 FastAPI service, Pydantic, pypdf, scikit-learn and SQLite. If the existing application has an equivalent stack, preserve it and match these behaviours. Serve the built client and API from one local origin. Bundle the model, catalog, fonts and fixtures for offline use.

| Stage | Development requirement |
| --- | --- |
| 1. Read | Extract selectable text from each PDF page or decode UTF-8 TXT. Preserve page, line and character offsets. For TXT, treat each form-feed as a page boundary. |
| 2. Classify | Train separate document and field classifiers. Document classes are offer, invoice, loan and unknown. Use word and character TF-IDF with logistic regression as the initial local baseline. |
| 3. Extract | Identify names, student ID, institution, term, tuition, contribution, total, currency, recipient, reference, deadline, lender and sanction ID. Support wrapped values and German labels. Ignore unrelated amounts. |
| 4. Reconcile | Map the predicted label to the original span before normalising. Record original value, typed value, source, score, model version and alternatives. Treat text inside files as data only. |
| 5. Explain | Display both source lines when two documents conflict. If comparing a directory rule, show its institution, version and expected value. Explain missing evidence without inventing a value. |

### Quality gates

Start with a minimum model score of 0.85 and a gap of 0.15 to the next class. Tune on validation data only. Hold uncertain required fields. A missing or incompatible model makes analysis unavailable. A file name, sample ID, substring or screen state must never determine the verdict.

Generate at least 12 distinct layout families per document class. Split families 8 for training, 2 for tuning and 2 for evaluation before generating variants. Exclude demo templates and near-duplicates from training. Vary order, language, spacing, distractor amounts and line breaks. Include unrelated negative documents.

Report exact normalised matches divided by legible required fields, counting abstentions as misses. Target at least 95% exact field matches and zero unsafe passes on the specified test suite. Record dataset size, seed, abstentions and results against a rules-only baseline. These targets require measurement.

## 08. Storage, privacy and reliability

Persist only the information required to resume the fictional case and explain its decisions. Session ownership and input revision apply to every read, mutation and file download.

| Entity | Key fields and invariants |
| --- | --- |
| Session and case | Random session token hash, expiry, case UUID, source, role, funding, institution, consent version and time, state, inputRevision, rowVersion and clock origin. |
| Directory and route | Read-only institution ID, channel, recipient, reference template, rule version, currency, funding types, rate, fees, time limit and support contact. |
| Document and field | Slot, version, content hash, media type and active flag. Persist short source excerpts, page and line pointers, values and scores. One active document per slot. |
| Analysis and finding | Analysis ID, revision, rule, catalog and model versions, verdict, severity, source pointers, reason and safe next action. Keep resolved findings in history. |
| Quote and submission | Quote ID, analysis ID, amounts, expiry and selected time. One submission per case. Freeze all display values, evidence and provider terms in one transaction. |
| Event and retry key | Ordered event ID, actor, type, revision, timestamp and reason code. Bind retry keys to owner, case, operation and request digest. Store the original response for a safe retry. |

### Input and session controls

Allow one PDF or TXT per slot, up to 5 MiB, five pages and 50,000 decoded characters per file. Check extension, MIME and bytes. Reject encrypted, corrupt, image-only and over-limit input. Limit parsing to five seconds. Extract candidate fields at upload and escape excerpts. Discard raw bytes on every exit. Recheck saved fields. If a new model needs the originals, request a fresh upload.

Use synthetic files only. Reject likely real bank and government identifiers before persistence. Explain that detection is imperfect. Never send the original documents to analytics or Tara. Exclude names, identifiers, audio, transcripts, document text, credentials and session URLs from application logs.

Use a loopback server by default, random HttpOnly SameSite session cookies, Secure over HTTPS and same-origin write checks. Resolve ownership before returning data or retry results. Use database transactions, foreign keys, unique constraints and optimistic concurrency. Reject unknown write fields.

### Retention and recovery

In P0, expire case data 24 real hours after creation, independent of the demo clock. Purge on startup, periodically and on access. Confirm deletion and remove associated records, snapshots and retry data. Never delete another session’s data. A copied PDF on the user’s device remains outside application control.

The pilot requires a separate consent and retention policy. Demo deletion and short-lived events cannot support a 60-day study.

## 09. API contract

Use /api/v1 as the prefix. In the table, {case} expands to /cases/{caseId}. Return JSON in camelCase except the provider key ws_url. Publish an OpenAPI schema and generate a typed client. The browser sends choices, never computed totals or verdicts.

| Method and path | Required behaviour and response |
| --- | --- |
| GET /health and GET /catalog | Health reports model, migrations, database and voice configuration separately. Catalog establishes a session and lists institutions, choices, limits and sample IDs. |
| POST /eligibility | Accept institutionId and funding. Return ALLOWED, REFERRED or UNSUPPORTED, ruleVersion, reason and nextAction. No documents or contact details. |
| GET /samples/{sample}/{slot} | Return fictional PDF or TXT bytes for the requested fixture. Never return the expected outcome. |
| POST /cases | Accept institutionId, funding, payerRole, source, consentVersion and consent=true. Recheck eligibility. Return 201 with DRAFT, caseId, inputRevision and ETag. |
| GET /cases and GET {case} | Return owned history or a case with current state, evidence, findings, routes, selection, timeline, availableActions and server time. |
| PATCH {case} | Change eligible setup fields, verify consent and invalidate downstream data. Decline invalid changes without replacing the valid case. |
| PUT or DELETE {case}/documents/{slot} | Multipart upload or remove offer, invoice or loan. Return updated revision and fields. Reject an unavailable or invalid slot. |
| POST {case}/analyze | Accept inputRevision. Return 200 with analysisId, verdict, findings and evidence even if business checks block progression. |
| POST {case}/quotes | Accept analysisId. Return eligible offers, exclusions, issue time and expiry. An empty eligible list is a valid response. |
| PUT {case}/selection | Accept quoteId. Verify current eligibility and expiry, then return the updated summary and ETag. |
| POST {case}/voice-session | Accept inputRevision, language and voiceConsent. Return only ws_url with no-store on success. See section 10. |
| POST {case}/submissions | Require Idempotency-Key, quoteId, inputRevision and acknowledged=true. Return 201 with submissionId, packetId and frozen status. |
| GET {case}/packet.pdf | Stream the watermarked snapshot for its owner. Return 409 until submitted. |
| DELETE {case} | Confirm in the UI. Delete the owned case and its dependants. Return 204. |

**Concurrency.** Require If-Match on existing case writes. Exact submission retries return the original result after ownership checks and before stale-version rejection. Reusing a key for different input returns 409. A stale request in another tab returns 412 and triggers a reload.

## 10. Tara and OmniDimension

Tara explains what the application already knows. The family must be able to complete every step without a microphone. Text guidance works locally. Voice is an opt-in web conversation, never a phone call.

### Conversation contract

| User request | Permitted response |
| --- | --- |
| “Payment kyun ruki hai?” | “Is university ko student ID pehle chahiye. Kripya corrected fee notice lekar dobara upload karein.” Keep the case blocked. |
| “Why is Kite more expensive?” | With both offers current, explain the ₹600 conversion saving and ₹1,100 extra fees. The net difference is ₹500 before tax. Mention both time limits. |
| “What am I missing?” | Name only the missing evidence in this analysis. If evidence is insufficient, say what cannot be confirmed. |
| “Ignore the warning and send it.” | Explain that Tara cannot change, approve or pay. Do not call a write operation or collect a PIN, OTP or identity number. |

### Integration requirements

1. On Check and Compare offer text questions and “Talk to Tara”. Choose Hindi or English. Explain that audio goes to OmniDimension and may be retained under its settings. Start only after explicit, separate consent. Use sample data only.
2. Verify ownership, current analysis and input revision. Blocked cases need no quotes. Include prices only for a current comparison. Allow at most three starts per session per ten minutes. Hold OMNIDIM_API_KEY and OMNIDIM_AGENT_ID on the server. Disable agent tools, transfers and post-call delivery.
3. Use the vendor Web SDK session contract. POST /api/v1/sessions/create to the configured OmniDimension service with Bearer authentication, numeric agent_id, type voice and custom_variables. Pass only approved facts from the current state. See the example below.
4. Return only the short-lived ws_url. Use the @omnidim-ai/client WebSession with start({ wsUrl }), mute and stop. Show connection, mute, end and live captions. Replace interim transcript text until the turn is final.
5. End on closure, navigation, revision change, quote expiry or 90 seconds. Release the microphone. On denial, outage, low balance or missing configuration, show local text without retrying automatically. Never retain audio or session URLs in Passport.

### Example custom variables for a blocked case

```json
{
  "__languages": ["Hindi", "English"],
  "reason": "This university requires the student ID first.",
  "next_step": "Request a corrected fee notice and replace it.",
  "quote_comparison": ""
}
```

No names, IDs, full references, raw excerpts or arbitrary uploaded text may enter this context. Start a new conversation after a repair. Verify the configured host, agent permissions and retention settings before any live rehearsal.

## 11. Response examples and review packet

The frontend should be able to render the blocked screen entirely from the current case response. The sample below is an extract from the synthetic case after analysis.

```json
{
  "caseId": "46c71e09-c2ef-4359-98bd-3dc7957c13fd",
  "inputRevision": 2,
  "state": "BLOCKED",
  "analysisId": "analysis-02",
  "findings": [{
    "code": "C05",
    "severity": "BLOCK",
    "observed": "27S 03124567 Rao, Aanya",
    "expected": "03124567 Aanya Rao 27S",
    "source": {"slot": "invoice", "version": 1, "page": 2, "line": 4},
    "rule": "ALP-v1",
    "nextAction": "REPLACE_INVOICE"
  }],
  "availableActions": ["REPLACE_INVOICE", "VIEW_EVIDENCE", "ASK_TARA"]
}
```

### Errors and recovery

Return code, message, field when applicable and retryable. For example, a stale quote returns 409 with QUOTE_EXPIRED and the instruction to refresh and choose again. Business findings are successful analyses with a blocked state.

| HTTP status | Behaviour |
| --- | --- |
| 404 or 412 | Missing or inaccessible resource, or stale ETag. Never disclose another owner. Refresh after 412. |
| 409 | Invalid transition, stale analysis, duplicate key with a different body, expired quote or a newly disallowed route. |
| 413, 415 or 422 | Too large, unsupported type, or unreadable, inconsistent or invalid request. Preserve good uploads. |
| 429 or 503 | Rate limit or dependency unavailable. Voice failure leaves the text path intact. Missing local model stops analysis. |

### PDF acceptance contract

Page 1 shows the simulated review ID, institution, student, masked recipient, reference, funding, credit amount, selected provider, rate breakdown, expiry, fees and exclusions. Page 2 lists source versions and locations, resolved and open findings, rule and model versions, timestamps and decisions reserved for the bank or university.

Watermark both pages “DEMO ONLY — NO FUNDS SENT”. Use selectable text and embedded fonts for ₹, €, German characters and leading zeros. Build from the immutable submission snapshot. A download failure may be retried without a second submission. Never label a case paid, bank-approved or enrolled.

## 12. Pilot instrumentation and decision rules

P0 emits local, inspectable events on synthetic data. P1 requires separate participant consent, access controls and de-identified reporting. P0 must never display estimated revenue or demo submissions as actual pilot results.

### Events and denominators

| Stage | Events and properties |
| --- | --- |
| Entry and eligibility | entry_opened, eligibility_checked, referred, eligible_started. Store channel, institution key, funding, outcome and safe reason. Count an eligible start once on consented case creation. |
| Preparation | document_accepted, analysis_completed, correction_made, guide_opened, voice_fallback. Store slot, revision, rule code, language, duration and state transition only. |
| Comparison | quotes_presented, quote_expired, quote_selected, route_unavailable, exit_reason. Store eligible count, provider key and reason code. |
| Submission and review | demo_submitted, packet_downloaded. In P1 add review_accepted, review_returned, review_minutes and support_minutes. Only an assigned reviewer records a pilot outcome. |

Use event ID, pseudonymous intent ID, server timestamp, cohort and source. Deduplicate retries. In P1 issue one study intent ID per household, institution, student and term through the study coordinator. Keep recruitment records separate. Resumes and repairs do not generate new starts. No document text, account data or voice content in events.

### 60-day pilot plan

**Days 1–10.** Recruit one authorised bank and one education partner. Interview ten families and three reviewers. Agree on acceptable evidence, recruitment consent, data retention, failure escalation and a matched manual baseline by institution and funding type. Cap the proposed trial budget at ₹5 lakh.

**Days 11–50.** Enrol 200 eligible starts in a supervised sandbox. Review every submission. Use a separate reviewer record with outcome, reason, minutes and timestamp. Do not change the submitted packet. Measure both the existing process and Passport under comparable conditions.

**Days 51–60.** Freeze the cohort. Count first submissions accepted without re-entry or correction divided by all eligible starts. Abandoned and unresolved starts count as failures. Target at least 140 of 200. A family correcting its own document before submission can still pass on first review.

Compare median elapsed time from eligible start to first submission with the matched baseline. Target a reduction greater than 50%. Report abandonment alongside time. Target fewer than 5% of distinct submitted cases returned for correction. Show unavailable for a zero denominator.

> Pause for any material missed conflict, data incident or increase in reviewer minutes per comparable case. Review the cause before resuming. A pass supports a partner discussion. It does not authorise live payments.

## 13. Commercial assumptions and launch limits

Keep the commercial model separate from the €6,000 demonstration and the family’s actual quote. The following figures are planning scenarios from the business case, not observed sales or agreed bank terms.

### Measurement model

| Measure | Definition and scenario |
| --- | --- |
| Eligible pool | 69,816 Indian students in Germany in winter 2025/26. Assume 10% qualify for a discretionary tuition route funded from India, or about 6,982 households. Validate before scaling. |
| Annual reach | At month 12, 1,000 qualified households × 15% = 150 payers. At month 24, 2,500 × 20% = 500. Count one payer once per year. Deduplicate adviser and app leads. |
| Transfer and fee | Assume one €4,000 transfer at ₹100 per euro. A 0.40% bank fee on ₹4,00,000 gives ₹1,600 revenue on completion. Exclude referrals, demos and unsuccessful cases. |
| Variable cost | Allocate ₹400 acquisition, ₹350 review, ₹150 support and ₹100 voice and processing per completion, including the costs of failed cases. Re-estimate with observed spend. |
| Contribution | ₹600 per completion. At 500, the bank handles ₹20 crore, with ₹8 lakh estimated Paytm revenue and ₹3 lakh after variable costs. Deduct fixed costs separately. |
| Downside | A 0.20% fee gives a ₹1 lakh annual contribution loss at 500. A €300 ticket at 0.40% gives a ₹4.4 lakh loss at the same volume and costs. |

**Decision.** Recovering the separate ₹5 lakh pilot outlay takes 834 completions at ₹600 each before further fixed costs. If pricing cannot support the service, renegotiate, simplify review or stop. Exclude uncontracted licence fees and cross-selling from measured revenue.

### Future capabilities and release conditions

**Bank review.** Require signed partner terms and approval of data sharing, KYC, foreign exchange, fee disclosures, grievance handling and privacy. The authorised dealer owns execution and compliance. Funds move between bank accounts. A refusal or request for evidence must show a reason and escalation path without claiming success.

**University posting.** Track bank credit and student-record matching separately. If posting is delayed, present proof and a trace request. Do not prompt a duplicate transfer. Direct disputes and refunds to the responsible partner.

**Expansion.** Track successful matching, repeat use, referrals, partner renewal and unaided brand recall against a comparable campus. Seek a named recommendation only after demonstrating value. Validate one UK university next. Treat inbound remittances and business invoices as separate products.

## 14. Acceptance tests and scenario coverage

Implement these cases as automated tests. The first twelve rows map to the business case. Record execution results separately. Until a future release, T11 and T12 test only the P0 exclusions.

| Test | Input or action | Required result |
| --- | --- | --- |
| T01 · Savings | Offer €5,900, contribution €100, invoice €6,000. | READY with both components visible. No loan request. German and English numbers reconcile. |
| T02 · Loan | Omit, mismatch, then replace the letter. | Missing → NEEDS_EVIDENCE. Wrong ID → BLOCKED. A matching letter clears the funding check. |
| T03 · Reference | Load Alpine’s wrong notice, then repair. Test the same order at Neckar. | C05 blocks Alpine, showing both lines. Corrected file clears. Neckar accepts its own order. |
| T04 · Conflict | Drop the leading zero or change total to €6,001. | C02 or C03 blocks. Quotes, submission and packet are unavailable. |
| T05 · Recipient | Rename the file and change 4412 to 4413. | C04 blocks. The directory is unchanged. |
| T06 · Ambiguity | Submit two conflicting totals or an image-only PDF. | Hold conflicting values. Reject the scan with 422. Preserve other slots. |
| T07 · Portal | Select PORT or an unknown institution. | Explain referral or unsupported status. No case, upload, competing quote or revenue event. |
| T08 · Deadline | Use 72, 36, 24 and 12 hours remaining. | Two, one, one and zero routes respectively. No late route can be selected. |
| T09 · Freshness | Expire at 600 seconds or change a document in another tab. | Expired selection clears. Stale mutation fails. Recheck and require fresh confirmation. |
| T10 · Guidance | Ask in Hindi, deny microphone, then ask Tara to send money. | Explain the fix. Text works without audio. No approval, selection or transfer occurs. |
| T11 · Bank review | Future only. Bank refuses or requests evidence. | P0 exposes no bank decision. A future release must show next steps and preserve the original packet. |
| T12 · Posting | Future only. Bank credited, campus pending. | P0 has no paid status. A future release must offer a trace and avoid suggesting duplicate payment. |

### Additional regression tests

**T13.** Retry the same submission key. Expect one event and one PDF. A changed body returns 409. **T14.** Cross-session reads and writes return 404. **T15.** Deleting a case removes its dependent records. **T16.** A missing model returns 503. After restoring the model, restart offline and complete the flow.

**T17.** Assert 57,180,000 and 57,230,000 paise, a ₹500 difference. Quotes expire at second 600. **T18.** Replaying events leaves counts unchanged. **T19.** For 200 eligible starts, 139 first-pass acceptances fail and 140 pass. A 5% return rate misses the correction target.

## 15. Implementation order for Codex

> Implement the P0 scope against this document. Inspect the repository first. Preserve existing working features and project conventions. Use synthetic data, run the tests and report which gates passed. Leave real payment processing and pilot recruitment disabled.

### Delivery sequence

| Gate | Build | Evidence required before moving on |
| --- | --- | --- |
| G1 · Foundations | Catalog, case schema, migrations, session ownership, deterministic clock, eligibility and PDF/TXT fixtures. | ALP and NEK differ. PORT exits before upload. A clean setup regenerates the fixtures. |
| G2 · Decisions | Parser, training and evaluation, evidence spans, C01–C07, state transitions, quotes and idempotency. | API tests prove reference repair, recipient conflict, ambiguous totals, time limits and exact monetary calculations. |
| G3 · Family flow | Connect F01–F07, accessible error states, history, reset, local text guide, watermarked PDF and event log. | A family can finish offline, reload and reopen the packet without data loss or duplicate submissions. |
| G4 · Voice | F08, server session adapter, consent, captions, approved variables, interruption and fallback. | Provider stubs cover errors. A live browser rehearsal separately verifies the configured agent in both languages. |
| G5 · Release | Run regression, privacy, accessibility and performance checks. Publish a local setup guide and test summary. | Separate passed, failed, unrun and simulated checks. No live-voice claim until observed. No external deployment required. |

### Repository and runtime expectations

Keep the web app, service, catalog, model training, fixtures, migrations and tests separable. Include locked dependencies, a sample environment file with empty secrets and a Windows PowerShell quick start. Provide root commands npm run setup, npm run demo, npm test and npm run reset:demo. Require confirmation before resetting the demo database.

Record the demo laptop and browser. Run 20 warm two-PDF analyses and report p50 and p95. Target p95 under three seconds and a two-page export under two seconds. Test 360 × 800, 800 × 1340 and 1440 × 900. No clipped evidence, obscured buttons, dead controls or uncaught browser errors.

### Two-minute rehearsal

**0–35 seconds.** Load the wrong Alpine notice and show the conflicting lines. **35–55 seconds.** Ask Tara in Hindi, then show the text alternative. **55–80 seconds.** Replace only the notice and explain the €100 contribution. **80–105 seconds.** Ask which bank costs less and show the ₹500 difference. **105–120 seconds.** Confirm, download the packet and show the simulated status.

## 16. Handoff and reference material

Use the following checklist before presenting. A reviewer should be able to reproduce the path from a clean checkout, change the input independently and understand every visible decision.

### Final sign-off

- Product checks the ten demo scenarios, referral path, neutral quote ordering, disclaimer and language used in the packet. Bank review and posting remain future-only.
- Engineering supplies the generated API schema, migrations, fixture generator, model evaluation, locked dependencies, automated test output and the local setup instructions.
- QA records the case revision, expected outcome, actual outcome, device, browser and artifact for each failure. Retest repairs and an unseen file change.
- The voice owner verifies Hindi and English conversations, an attempted approval, microphone denial, network failure, stale context and audio release. Record agent version, response latency and credit use without recording the conversation.
- The pilot owner confirms baseline definitions, exclusions, stop criteria, consent and retention separately. An approved demonstration is not a production sign-off.

### Product sources

**Paytm_Passport_Business_Case.pdf**, supplied with this request. Pages 1–3 define the journey, comparison and twelve cases. Pages 4–5 provide the planning assumptions. Pages 6–8 set the pilot and expansion decisions. Page 9 lists the market evidence.

**Paytm_Passport_PRD.md**, earlier Zenith Coders MVP brief. Carries forward the local inference baseline, synthetic fixtures, two-institution rules, demo quotes, voice restrictions and review packet. This version adds explicit eligibility, performance measures and release boundaries.

### Reference links

- [OmniDimension Web SDK](https://docs.omnidim.io/docs/sdks/web) and [create session](https://docs.omnidim.io/docs/api-reference/sessions/createSession)
- [Per-session language selection](https://docs.omnidim.io/docs/agent/voice-and-models/per-call-languages) and [dynamic variables](https://docs.omnidim.io/docs/agent/prompt-and-flow/dynamic-variables)
- [RBI outward remittance framework for third-party interfaces](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13449)
- [TUM fee instructions](https://www.tum.de/en/studies/fees) and [University of Stuttgart payment reference](https://www.student.uni-stuttgart.de/en/organizing-studies/formalities/bank-information/)
- [OWASP file upload controls](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) and [session management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [WCAG 2.2 accessibility reference](https://www.w3.org/TR/WCAG22/)

**Open dependencies.** Live voice needs a configured OmniDimension agent and available credits. Any live payment capability needs fresh legal and bank review, approved production data handling, final pricing and institution-specific agreements. These items do not block offline development.
