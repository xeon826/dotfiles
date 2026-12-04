# gd_vj fresh-instance refill + submit (<employer> 8th run, <tracker-row>, this cycle) — submitted + APPLIED-LISTING PROOF

Full completion of a resumed gd_vj draft whose committed state did NOT carry the way the
<employer> resumed-draft shape suggested. Lesson: **"resumed draft" resumes MODULE POSITIONS, not
module CONTENTS** — budget a full verify-and-refill pass on every module.

## Fresh-instance loss pattern (re-confirmed ×2 — <employer> <tracker-row> + <employer> <tracker-row>, same day)

- Resume: the account-library radio auto-picks the NEWEST library upload — the stale
  <employer> pdf was checked on the <employer> flow. Always identify radios by container text,
  never position; swap via "Resume options" → hidden `input[type=file]` upload (proof =
  radio.checked + "Uploaded just now" + filename).
- Screener checkbox-pairs (check-if-YES semantics): consent + work-auth arrive EMPTY,
  sponsorship carries No (this cycle pattern re-confirmed). `input.click()` on the INPUT binds.
- Cover letter does NOT carry — slot reads "No cover letter or additional documents added"
  → the ADD path (in-frame "Add" → `/resume-module/additional-documents` editor,
  textarea[aria-label="Write a cover letter"], 0/4000 counter).
- Question TEXT fields partially carry (stale values return: <employer> pay re-decayed
  165000→140000, City carried a stale "Remote US" from older responses) — verify EVERY
  field against the record, repair by MCP fill clear:true, settle-reverify ~8s.

## Letter paste (static-letter era)

- The "2211 chars EXACT" historical target was the PRE-FINAL this cycle draft text. The
  authority is the current `.operator/cover-letter-static.md` body (2130 chars trailing
  newline stripped). Verify: value.length === source length, NO literal backslash-n
  substring, counter equals length (2130 / 4000).
- Safe embedding: JSON.stringify the letter in Code Mode → the \n escapes decode to REAL
  newlines when the eval parses the literal. Never build paste strings with escaped-join.

## THE GO-BACK HAZARD (self-inflicted, guard-caught)

`click({selector:"button"})` matches the FIRST button — on the review module that is "Go
back", which soft-navigates to questions/1. State persists server-side (checkboxes intact
on re-entry; letter stayed attached) but the review walk repeats. Rule: NEVER blind-click a
tag selector on smartapply — mark-then-click with an exact `#id` (set in the same eval as
the URL guard), every time, including "obvious" submits.

## Submit + proof (first gd_vj SUBMIT in the ledger)

- Submit button rendered ENABLED (no data-agent-halt — differs from <employer> this cycle) with an
  invisible reCAPTCHA Enterprise anchor iframe present. Treated as warming-SOP case (not a
  wall): elementFromPoint pre-check + trusted marked-selector click → passed clean, no
  challenge, flow closed to the source listing.
- **System of record for gd_vj submits: myjobs.indeed.com/applied** — the fills profile's
  Indeed member session is live (library + previous-responses seeds prove it); the entry
  renders "<employer> · Remote — Applied on Glassdoor today". This is the ONLY reliable
  post-submit proof: performance entries die with the SPA document and the fetch-tap wrapper
  is bypassed by the bundle.
- Tab disambiguation: with a parked sibling flow open, Easy Apply's "new tab" detection can
  match the SIBLING's review tab first — enumerate smartapply tabs and identify by in-page
  job title before binding (targetId as the churn-proof handle).
