# greenhouse/24 — <employer> remix-css fill on the PATCHRIGHT surface (<tracker-row>, parked at Review)

this cycle <employer> Staff SWE (gh_jid <posting-id>, board `<employer>`). First full GH remix-css pass on the
patchright MCP surface — parked at Review (Submit untouched). Several greenhouse/18–22 findings are
surface-dependent; this file records what changes on patchright.

## Entry

- ATS resolved FREE via boards-api: `boards-api.greenhouse.io/v1/boards/<token>/jobs` → match title →
  `absolute_url` = `<employer>.org/careers/application/?gh_jid=<jid>` (careers wrapper).
- The wrapper embeds GH in `iframe#grnhse_iframe` → navigate TOP-LEVEL to the iframe's current `src`
  VERBATIM (`job-boards.greenhouse.io/embed/job_app?for=<employer>&validityToken=…&token=<jid>`) — form
  renders main-frame (`form#application-form`), all tools work. (validityToken present = safest; the
  plain `?token=&for=` embed also exists in SKILL §7.)

## Patchright surface facts (differences from the browser-harness GH ledger)

- **browser_evaluate runs in an ISOLATED world — `__reactFiber$`/`__reactProps$` keys are INVISIBLE.**
  The greenhouse/18 fiber recipe (props.onChange / loadOptions) is DEAD here. Zero `__react*` keys on
  ANY element (verified on text inputs too). Driver = trusted Playwright input instead.
- **async IIFE evaluate serializes as `{}`** (Promise not awaited) and Code Mode has NO timers —
  split async flows: trigger with trusted typing (kicks the async load), then a SEPARATE evaluate
  reads the settled DOM. Each evaluate is a fresh isolated-world run; DOM state persists.
- **browser_evaluate returns PARSED OBJECTS** — guard `typeof r === 'string' ? JSON.parse(r) : r`;
  JSON.parse on the object form chokes "[object Object]".

## React-select recipe on patchright (remix-css)

1. `browser_click('#<field>')` — trusted click OPENS the menu (aria-expanded=true). The old "real
   clicks only focus / menu never opens" finding was from a broken-input-routing browser-harness
   session — does NOT reproduce on patchright.
2. `browser_type('#<field>', '<filter text>')` — human-like typing filters the list; for typeaheads
   with decoys type the FULL string ("<home-city-state>") to collapse to one option.
3. Option ids follow `react-select-<field>-option-N` → `browser_click('#react-select-<field>-option-N')`
   (click the exact option by id; Enter-commit also works when the first option is the only match —
   `aria-activedescendant` proves the highlight before Enter).
4. Verify: `[class*="singleValue"]` textContent array (DOM order = fill order). `#country` renders
   the dial code ("United States +1" commits as "+1").
5. **Listbox scoping trap:** the intl-tel-input phone widget renders `[role=listbox]#iti-0__country-listbox`
   in the DOM even when its dropdown is CLOSED — bare `document.querySelector('[role=listbox]')`
   returns it first and lies about which menu is open. Scope: `[role=listbox][id*="<field>"]`
   (react-select listbox ids are `react-select-<field>-listbox`).

## Fields seen (<employer> board)

- Text: first/last/preferred name, email, `#phone` (browser_fill takes "<phone-formatted>" as-is; ITI
  country pre-set United States +1 — read `.iti__selected-country` aria-label), `question_*` LinkedIn
  (required), Website, "How did you hear" (plain text — no select on this board).
- Selects: `#country` (244 dial codes), `#candidate-location` (async typeahead), sponsorship question
  (Yes option-0 / No option-1).
- Uploads: `input#resume`, `input#cover_letter` (accept .pdf,.doc,.docx,.txt,.rtf).
- **NO salary / years / start / relocate / EEO fields on this board** — check per-board before
  assuming the standard question set.
- Invisible reCAPTCHA Enterprise rides the wrapper page (scored, not solvable) — submit-phase risk,
  N/A for a Review park.

## Uploads on patchright

- `browser_file_upload({ selector: 'input#resume', paths: [<abs paths>], timeout })` — the param is
  **`paths`**, not `files`. One call per input; multi-file = one call with several paths (else
  FileList replace).
- **The file inputs MORPH AWAY after upload** — `document.querySelector('#resume')` returns null
  afterward; `input.files` is NOT readable post-upload on this UI. Staging proof = the
  `.file-upload__filename` chips (exact staged filename) + label row "Resume/CV*" / "Cover Letter*".
  Do not re-upload on a MISSING-input readback.

## Required-field scan gotcha

Each react-select carries a hidden `<input class="remix-css-1a0ro4n-requiredInput" required>` whose
`.value` stays "" forever — required-scans on `input.value` flag country/location/sponsorship as
unfilled false positives. Verify selects via singleValue displays + screenshot (ground truth).

## Proven vs failed (this fill)

**Worked:** top-level embed nav via iframe src; browser_fill on all 8 text fields (committed first
pass, zero re-fills); click→type→click-by-id on all three react-selects; full-string location filter;
chips-based upload proof; final screenshot as Review-park ground truth (every value visually
confirmed, 0 `[aria-invalid=true]`).

**Failed (do not retry):** fiber walk on patchright (isolated world — no React keys, returns NO
FIBER for every element); async IIFE evaluate (returns `{}`); `browser_wait_for('input, form')`
(strict-mode violation on multi-match — wait on a unique selector); bare `[role=listbox]` queries
(ITI node shadows the real menu); `browser_file_upload` with `files:` param (schema wants `paths`).

**Park state:** browser left open at the embed URL; "Submit application" present + untouched;
screenshot + zero errors + chips = handoff proof. Submit was NOT clicked (Review park per pipeline).
