# iCIMS already-applied adjudication + patchright login (<employer> req <req-id>, this cycle)

Fill lane terminated EARLY by adjudication: the application was ALREADY submitted (prior
ceremony this cycle — account + application completed after Josh hand-solved the entry
hCaptcha image challenge that stopped the agent; see SKILL §7 iCIMS). No resume work, no
form fills, no submit attempts. This snippet records the adjudication recipe and the
surface facts proven on the PATCHRIGHT MCP surface.

## ALREADY-APPLIED ADJUDICATION (run this BEFORE any fill work on a repeat visit)

Two system-of-record surfaces, both read via the top doc's `#icims_content_iframe`
`contentDocument`:

1. **Apply-URL landing for an already-applied candidate does NOT open the application
   form.** Logging in via `/jobs/<req>/login` redirects straight to
   `/jobs/<req>/job?mode=submit_apply` whose iframe body reads:
   "Your application was submitted successfully. Thank you for applying. /
   You are currently submitted to this job." — the same confirmation screen iCIMS
   shows after a fresh submit (ledger 01 `mode=submit_apply`).
2. **Dashboard application table** (`/jobs/dashboard?hashed=<n>`): "Job Applications"
   section, one row per application — `ID | Title | Status | Actions` →
   `2026-8362 | Senior Software Engineer – Copilot Agent Automations | In Review | Withdraw`.
   A **Withdraw action is only offered on submitted applications** (no such button on
   drafts) — status + withdraw together are proof. "In Review" is the candidate-visible
   post-submission employer status.

→ STOP. Never re-fill, never double-apply. Report to the orchestrator (row state is
theirs). Evidence: screenshot + iframe innerText + table-row read.
Evidence shot: `/tmp/opencode/icims-8362-evidence-dashboard.png` (ephemeral).

**Which resume went out:** candidate profile (`/jobs/candidate?back=dashboard&in_iframe=1`)
Resume section renders the stored file chip — here `Resume202611280859.pdf` (timestamp
in the filename = upload moment). Read-only; useful for the keep-vs-withdraw+reapply call.

## Liveness ×2 (both free, no firecrawl)

- iCIMS apply landing `/jobs/<req>/login` renders the email+consent gate (not a dead-req
  page). Dead-req pages and 404s look different.
- Jibe employer board search API: `GET https://<employer-careers-domain>/api/jobs?keywords=<req#>`
  → `{jobs:[{data:{req_id,title,location,...}}]}`. **Rows nest under `.data`** — read
  `j.data.req_id`, NOT `j.id` (j.id is null; a naive `.id` read produces false-miss).
  `GET /api/jobs/<req>` is a 404 HTML page — no REST detail endpoint (don't use it as a
  dead signal).

## Auth flow as experienced (existing account, patchright surface)

1. **Gate** (`/jobs/<req>/login`, iframe): `input#email` (name `css_loginName`) +
   `input#accept_gdpr` consent checkbox ("I accept" Candidate Privacy Policy);
   `#enterEmailSubmitButton` ("Next") is disabled until BOTH register. Trusted
   `browser_iframe_click` + `browser_iframe_fill` bind both (real input events).
2. **Auth0 universal login** (top-level nav, re-proving ledger 01):
   `login.icims.com/u/login/password?state=…` — "Enter Your Password" heading,
   `input#password`, `button[name="action"]` = Continue. An email with an existing
   account routes here directly (no email-code stage).
3. **Redirect back** to the ATS with `hashed=` session param in the iframe src.
   The entry hCaptcha ("Protected by hCaptcha" footer) passed INVISIBLY on this run —
   the `h-captcha-response` token appears in the post-login iframe src. Only failed/
   stale interactions trigger the image challenge (ledger 01 / SKILL §7).

## Patchright surface facts (this ATS)

- `browser_start` (persistent profile `~/.config/patchright-fills`) → `browser_navigate`
  → whole flow ran clean: no attestation-gate weirdness, no silent submit-disarm class
  behavior observed (no submits attempted — moot on this lane).
- Iframe reads: top-doc eval → `document.querySelector('#icims_content_iframe').contentDocument`
  works on patchright (same as ledger 01's CSS-never-pierces note applies to CSS-selector
  TOOLS; direct contentDocument eval is the read path).
- **`browser_fill` param is `text`, NOT `value`** (same typed-MCP shape as agent-browser;
  `browser_iframe_fill` takes `value` — inconsistent pair, verify per call).
- **POSTBACK re-render invalidates `#icims_content_iframe`** (null contentDocument
  TypeError right after clicking gate Next) — re-probe the top doc for the new structure
  before the next iframe read; the page may have top-level-navigated to login.icims.com.

## Failed / hazards (do not repeat)

- **Wrong-shape secret-bearing call**: `browser_fill({value: <password>})` errored
  "Missing key: text" and **the error echo printed the password into the tool transcript**.
  Rule: before ANY secret-bearing call, confirm the param name from the tool catalog
  FIRST (search the signature); never discover shapes with secret values in the payload.
  Fetch the secret via `bitwarden.get({object:"item", id})` inside the same execute call
  as the fill; keep it out of every other argument object.
- Vault re-entry on a repeat visit: `bitwarden.list({type:"items"})` → filter for the
  ATS name → `get({object:"item", id})` → login-first. Entry "<employer> Careers (iCIMS)"
  carried a notes line naming the req + creation date — that note was the first clue the
  this cycle attempt had gone further than the skill's captcha-halt record implied. Read vault
  notes for prior-attempt context BEFORE assuming a fresh signup.

## Delta (2nd tenant, later this cycle — parked draft, submitted in between)

- **Adjudicate submitted-state BEFORE walking any flow.** A draft parked mid-wizard can be
  submitted by the human in between sessions (the sanctioned final-click path). Re-entry then
  lands the login DIRECTLY on `?mode=submit_apply` — "Your application was submitted
  successfully" / "You are currently submitted to this job" — with the Dashboard Past Job
  Submittals row reading Status **Received Submission** + a **Withdraw** action (Withdraw
  exists only on submitted apps). Two independent surfaces (banner + dashboard row) = system
  of record; STOP, never re-fill, never re-enter the req (double-apply hazard).
- **hCaptcha differential, same tenant ×2 surfaces:** the entry gate drew a DETERMINISTIC
  drag-puzzle twice on Helium/agent-browser but passed INVISIBLY on patchright real Chrome
  (no widget mounted; `h-captcha-response=P1_…` pass token visible in the post-login redirect
  URL). Same CDP-channel artifact class as Workday's InteractionBroker attestation — iCIMS
  entry gates join the patchright carve-out list. Consistent-but-unproven: a parked fill's
  final-step "renders EMPTY (0 fields/0 buttons)" on Helium/agent-browser is plausibly the
  same attestation-class render suppression — re-verify on patchright when the flow is still
  open; never reach it here to compare (already submitted).
