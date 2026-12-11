# Culture Index survey (go.cultureindex.com/s/<code>) — full recipe, proven this cycle (<employer> <tracker-row>)

Angular (Material) SPA, public link, no login. Reached via Glassdoor SmartApply question
"Did you complete the Culture Index survey using this link: <url>" — the link is ALSO in
the JD text on the questions module. Survey = 4 stages: job-select portal → identity →
2 trait-chip lists → registration (resume upload etc). Progress is NOT persisted
server-side mid-flow in practice — one tab navigation loses everything; do it in one
pass, atomically. Survey submit ends with "Thank you. Please close the window."

All steps below ran via agent-browser MCP eval with an atomic guard:
`if (!location.href.includes('cultureindex.com')) return WRONG_TAB;`
(Parallel-lane tab hijacks hit this lane twice — the guard converts a hijack into a
cheap re-open instead of wrong-tab writes. See SKILL §danger tab-war note.)

## Stage 0 — job-select portal
"Please select the jobs for which you are applying" lists EVERY open role of the
employer as `input[type=checkbox]` + label. Check ONLY the applying role:
```js
const target = [...document.querySelectorAll('input[type=checkbox]')]
  .find(b => (b.labels?.[0]?.innerText || '').includes('Engineer — Fundamental'));
target.click();  // native checkbox binds via el.click()
```
Then button `[innerText.trim() === 'Next Page']` (capital P — 'Next page' won't match).

## Stage 1 — identity (Angular Material)
Fields: `#mat-input-0` phone (aria "Phone Number"), `-1` email, `-2` Given Name,
`-3` Family Name, `#mat-select-2` Birth Month, `#mat-select-3` Birth Date
(month/day only — ask Josh; never fabricate), country select defaults US.
- Text fields: prototype setter + `new InputEvent('input', {bubbles:true})` — BUT the
  email field stayed `ng-pristine ng-invalid` after setter+input (display updated,
  Angular control never registered; form ng-invalid → Next silently no-ops). Fix that
  held: focus → `document.execCommand('insertText', false, value)` → change → blur.
  Verify per-field via the wrapping mat-form-field classes: `ng-dirty ng-valid`.
- Birth month/day: `matSelect.click()` opens `.cdk-overlay-container mat-option` list
  (plain el.click() works here); click option by exact text ('April (4)', '21');
  verify the select's innerText shows the picked label.
- Next → terms-consent page: one checkbox; `input.click()` sets `input.checked=true`
  while the mat-checkbox wrapper class stays unchecked (cosmetic) — and a "Registration
  Form Invalid" OK-dialog may pop on the following Next. Dismiss OKs; the form still
  accepts the input-level state (proven twice). If it blocks, host-click the
  mat-checkbox element instead.
- Identity "Birth Month & Day" is required and only validates AFTER all fields —
  a Next click with it empty silently no-ops (page re-render also CLEARED the email
  field once; always re-verify values after any failed Next).

## Stage 2 — trait chip grids ("Describe Who You Are" / "Describe How You Should Behave at Work")
~174 words render as custom `ci-toggle-chip` elements: `div.chip.unchecked.desktop`.
Click the chip; picked class becomes `chip checked ...`.
**Predicate trap:** `cls.includes('checked')` matches 'unchecked' too. Use:
```js
const isPicked = el => { const c = el.className || ''; return c.includes('checked') && !c.includes('unchecked'); };
```
Re-query per chip (Angular re-renders mid-loop), verify write-time, then a settle
re-verify pass before Next. A per-page instruction modal ("DIRECTIONS..." + OK) can
appear BEFORE the grid mounts (chips: 0) — dismiss OK and wait for the mount.
Answer doctrine: honest, moderate-extreme sparingly, job-anchored on the "should
behave" list, consistent across lists. Report picks as CLUSTERS only.

## Stage 3 — registration ("Applicant Details")
- Resume upload: `input#resume` + `input#coverLetter` (hidden). Make visible via JS
  (display:block + fixed top-left), stage via MCP upload tool on the id selector, then
  MOVE THE INPUTS OFF-SCREEN (`left:-9999px`) — fixed-positioned inputs intercept
  later clicks. Verify `files[0].name/size` byte-exact after staging.
- Selects: `#mat-select-4` Referrer, `-5` Education Level, `-6` Education Field,
  `-7` Employment Industry, `-8` (unlabeled) date-available — options "Now/2 weeks/
  4 weeks/More than 4 weeks" (answer-bank "two weeks from offer" → "2 weeks").
  **mat-select-4 quirk:** one instance refused to open its panel under every path
  (el.click on host + MDC trigger, synthetic mousedown, trusted CDP click, focused
  Enter — events verified arriving via capture-log + MutationObserver, zero overlay
  mounts, no thrown errors) while sibling selects opened with plain el.click().
  It had NO required marker → skipped as optional. Don't sink >8 calls; verify
  optional-ness (`aria-required`/asterisk) and move on.
- Education Level options include "Associate's Degree"/"Some College" — pick the
  truthful degree; Field may lack "General Studies" → "General".
- Applicant questions are CHECK-IF-YES semantics ("select the box if you answer Yes"):
  unchecked = No. Check the confirmed-Yes boxes via input.click(); conviction/
  misdemeanor boxes stay UNTOUCHED (rail + answer-bank No coincide); car/license from
  gmaj application_context. Verify Angular registration via
  mat-form-field ng-classes (checked boxes must be `ng-dirty ng-valid`).
- Textareas ("List last three employers", "experience/qualifications"): prototype
  setter + InputEvent; verify length. Number input (Years in Industry): same.

## Identity answers (per fill)
phone · email · name · birth month/day · car/license come from gmaj
get_application_context — pull at fill start, never hardcode here. Survey answers
as answered: felony/misdemeanor No · related No · Spanish No · office No (remote
role) · Referrer skipped (broken widget, optional).

## Variant — chips-only link (this cycle, Return <tracker-row>)
A direct role-scoped link (`/s/<code>` from a post-submit receipt) can skip stages
0/1/3 entirely: 2 trait grids → end screen — no job-select, no identity, no
registration (contact + resume already on file from the ATS app). Ran on browsermcp
(Josh's active Chrome tab, his explicit surface pick) instead of agent-browser:
- **browsermcp eval is SINGLE-LINE** — a multiline `eval "..."` breaks the
  one-command-per-line parser (every JS line becomes a phantom command). Write the
  whole arrow fn on one line; single quotes inside the double-quoted arg.
- Word matching: normalize both sides (`toLowerCase`, non-alpha → space) to absorb
  case/hyphen variants; guard 'likable'/'likeable'. 60/59 picks wrote + held
  (settle re-verify passed both pages), Next (`/next\s*page/i` on button innerText)
  advanced, end screen exact.
- The cookie-consent UI on the end screen (Reject All / Confirm Choices / Accept
  All buttons, 3 hidden radiogroups, stray inputs) is NOT survey questions — don't
  mistake it for scale/slider stages (there were none in this variant).
