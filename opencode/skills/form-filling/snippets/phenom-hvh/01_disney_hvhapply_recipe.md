# Phenom hvhapply (<employer> join.<employer-careers-domain>.com) — fill recipe

Verified this cycle, <employer> Experiences Sr Data Engineer (TWNTWDUS10161966EXTERNALENGLOBAL),
agent-browser MCP on fills-Helium. Parked at terminal Submit gate (Josh submits).

## Entry resolution

- Glassdoor "Apply on employer site" click DEAD-ENDS when logged out (no chain, no modal,
  no new tab; ATS URL absent from page HTML + RSC flight payload). Don't fight it —
  websearch the canonical req → <employer-careers-domain>.com posting → its "Apply Now" href is the
  Phenom apply URL: `join.<employer-careers-domain>.com/global/en/apply?jobSeqNo=...` which 302s to
  `/global/en/hvhapply?...` (high-volume single-page-per-stage wizard).

## Flow shape (4 stages + terminal gate)

1. Upload + My Information (contact block, how-heard, prior-employment, consents) → Next
2. My Experience (work rows + education + skills + website) → Next
3. Additional Questions (work-auth radios, sponsorship radios, reasons multiselect) → Next
4. Voluntary Disclosure (EEO p-dropdowns ×4 + T&C ack checkbox) → Next
5. Terminal "fireworks" page: ONE Submit button (`#phff-next-button` id REUSED from the
   stage Nexts — do not blind-click the id believing it's still "Next"). NO Previous on
   this stage — walk-back verification impossible; do all verification before leaving VD.

## Mechanics (all proven)

- **Resume upload**: `agent_browser_upload` on `input[type=file]` (Dropzone.js
  `dz-hidden-input`). `input.files` reads 0 AFTER success (Dropzone clears post-commit) —
  staging proof = filename chip + `resumeRelativePath` hidden input gaining a
  server path (`CareerConnectResources/...`). Do NOT re-upload on the 0-files readback.
- **Trusted fills bind natively** (Phenom V3 doctrine holds): `agent_browser_fill` with
  `clear:true` for texts + textareas; mark unlabeled textareas with `data-oc` attrs first
  (they have no ids).
- **PrimeNG multiselect (reasons)**: click the `.p-multiselect-trigger` to open; **click
  the checkbox INPUT directly** — `li.click()` bound only 1 of 2 on first attempt.
  Backing text input stays EMPTY even after commits; checkbox state inside the panel is
  the only truth. Re-dump `[type=checkbox]` per item label to verify.
- **p-dropdowns (EEO)**: trusted click on `span[role=combobox]` opens the panel; options
  are `.p-dropdown-panel li`; trusted click on the li commits + closes. Panel-close reads
  can be transiently stale (one read said panelsOpen:1, next said 0 + aria-expanded=false)
  — re-read before concluding a panel is stuck.
- **Required consent radios**: `futureOpportunitiesConsent` + `emailOptIn` are REQUIRED
  selections on this tenant (Next → "A selection is required to proceed."). Select "No"
  (decline) — conservative default; SMS (`consent`) + `whatsAppConsent` checkboxes are
  genuinely optional (no error when unchecked).
- **Parser damage seen**: seeds only the 3 most recent work rows (NO add-row control
  anywhere — older jobs un-addable, PDF carries them); glues the PROJECTS section onto
  the last work row's description (2,184-char contaminated tail; purge by rewriting the
  textarea with the work-history text only); skills textarea = kitchen-sink junk
  ("Marketo", "Eclipse, Lists, Stacks, Trees", "Feature Branch, Pull Request") — rewrite
  with the resume's curated list; two of three seeded education rows left required-Degree
  EMPTY.
- **<employer>-current pattern**: parser seeds the current row with empty endDate but DOES
  check `currentlyWorkHere` — verify `.checked`, don't re-check blindly.
- **Eval envelope**: results at `res.response.data.result` (response.data, not
  response.result) — composite returns built from the wrong path silently serialize `{}`.

## Session timing

Wizard loaded → terminal gate ≈ 10.5 min (well inside the 12-17 min window; no pauses).
Park handoff must tell Josh to Submit SOON — session-keyed draft does not survive
cross-browser and the window is ticking.
