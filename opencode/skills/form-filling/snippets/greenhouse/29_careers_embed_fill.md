# Greenhouse careers-SPA-embedded fill (<employer> careers.<employer>.com, <tracker-row> submitted this cycle)

**Surface:** agent-browser MCP on fills-Helium (headed, PIN_TAB, `--input-mode human`). First
GH careers-SPA embed fill with full submit proof on this surface.

## Entry / ATS resolution

- Board token is `<employer-board-slug>` (NOT `<employer>` — boards-api 404s "Job not found" on the
  company-name token). Free liveness check:
  `curl boards-api.greenhouse.io/v1/boards/<employer-board-slug>/jobs/<gh_jid>`.
- `boards.greenhouse.io/<employer-board-slug>/jobs/<id>` 302s to `careers.<employer>.com/en/jobs/<id>?gh_jid=<id>`
  (careers SPA). Apply form renders INLINE through `#grnhse_iframe` (cross-origin:
  job-boards.greenhouse.io inside careers.<employer>.com).
- iframe src carries a one-time `validityToken` — do NOT deep-link the embed URL (428 posture);
  the careers posting page IS the human path. "Apply Now" on the page is just an anchor to
  the iframe region.

## Fill mechanics (cross-origin iframe)

- Top-document `eval` CANNOT reach the form (SOP blocks cross-origin frames). A11y snapshot
  + ref-based act/type/click DO pierce. Upload tool takes the a11y ref directly.
- File inputs appear in the tree as `button "Attach"` annotated `: No file chosen` — those
  annotations ARE the file inputs; upload via `upload({selector:'@eN', files:[…]})`.
  NEVER click the Attach buttons (native chooser danger).
- Upload morphs the attach group away → replaced by a `Remove file` button = staging proof.
- **Combobox recipe (proven 11/11):** click combobox ref → `listbox` renders with option
  refs in a fresh snapshot → click option ref. Commit proof: a **`Clear selections` chip
  appears in the a11y tree** next to the field (chip-visible-on-this-embed = per-field
  commit proof WITHOUT DOM/screenshot per field). Final value verification = scroll +
  viewport screenshot bands (full-page capture of the careers page is too tall to read).
- Location typeahead: click → `type` (works) → async options render BOTH decoys
  ("<home-city-state-country>" vs "...Pennsylvania...") → click the exact
  full-text option ref.
- Phone auto-formats to `<phone-formatted>` on its own.

## Cover letter — TYPE-TOOL NEWLINE TRAP (cost one retry)

- MCP `type` into a multi-line textarea commits ONLY THE FIRST LINE ("Hello," = 6 chars
  readback; the rest is silently dropped — typing terminates at the first newline).
- `eval`-based setter paste (snippet 28's recipe) is unavailable on this embed (cross-origin).
- **Fix (verbatim-safe):** the Cover Letter field accepts `pdf, doc, docx, txt, rtf` —
  stage a clean `.txt` of the letter and upload it to the cover-letter file input.
  File landing REPLACES the "Enter manually" textarea (stale partial text unmounts with it).
  Chip filename + Remove-file = staging proof.

## Submit + proof

- Invisible reCAPTCHA badge present; gate PASSED agent-side on fills-Helium (no park needed).
- On the careers-SPA embed the TOP URL NEVER CHANGES on submit — confirmation renders
  inside the iframe: `heading "Success!"` + "Thanks for submitting your application" +
  Track-your-application pipeline. Network proof: GH loads `embed.job_app_.confirmation-*.js`
  + `locales/en/confirmation.*.json` right after the Submit click.
- **HAR/network capture is BROWSER-WIDE**: a sibling CAPTCHA-parked tab (Lever + hCaptcha)
  pollutes the request list — filter by ATS domain (greenhouse.io) before reading proof.

## Board shape (<employer> <employer-board-slug>, Principal SWE Breeze)

NO salary/comp field, NO years field, NO essay textareas, NO skills typeahead,
NO degree/school fields. Required: name/email/phone/country(+1)/location-city,
resume file; optional: preferred name, LinkedIn, cover letter. Custom questions:
AI-agent-in-production (Yes/No), time zone (ET/CT/MT/PT — note under field says teams
align ET/CT), travel confirm (single "Yes" option), work auth, sponsorship, gender,
race (Decline offered), veteran, disability CC-305, based-in-country/relocate,
English, previously-employed-at-<employer> (entity list + "No - Never been employed").
EEO answers all have decline-equivalents.
