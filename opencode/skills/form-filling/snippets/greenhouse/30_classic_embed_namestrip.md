# greenhouse/30 — <employer> classic-embed: name-strip bot defense + dead eval channel (patchright, this cycle <tracker-row>, parked)

## Surface facts (<employer> board, GH classic-embed hybrid)

- Board: `job-boards.greenhouse.io/embed/job_app?token=<jid>&for=<employer>`. Layout = OLD Rails-style
  form (Attach/Enter-manually docs, inline EEO before Submit, how-heard checkbox group) but ALL
  widgets are react-select under the hood (`select__*` classes, `react-select-<field>-option-N` ids).
- <employer> runs this req on GH — the `<employer>.wd1.myworkdayjobs.com` host exists but 404s/502s on every
  path and `<employer-careers-domain>` is NXDOMAIN. CXS/Workday probes misfire; `boards-api.greenhouse.io`
  is the liveness oracle (GET `/v1/boards/<employer>/jobs/<id>` → title/content/live). No account, no
  login, anonymous apply — no vault writes needed.
- Form fields: no comp field, no skills widget, no essays/years/degree. Cover letter slot present
  (Attach/Enter-manually). Invisible reCAPTCHA v3 (token mints at Submit, none during fill).

## NAME-STRIP bot defense (the headline learning)

Minutes after load, the GH JS rebuild (reCAPTCHA lazy-mount) strips **every `name` attribute** from
all inputs. Consequences:

1. `input[name="..."]` selectors match NOTHING after the strip → all fills target **by id**
   (`#first_name`, `#question_70998173`, `[id="question_70998174[]_765768497"]` — attribute selector
   handles bracket ids). The id set survives the rebuild.
2. Legacy shell inputs read `""` or stale server-rendered values after the strip (phone country read
   "United States" pre-strip, "" after) — **they are dead**; the react layer owns state and
   re-serializes by id at Submit. Never trust named-input readbacks for select-type fields.
3. Truth surfaces post-strip: visible `.select__single-value` renders (offsetParent-filtered),
   checkbox `.checked`, resume filename chip in body text, textarea `.value`.

Symptom signature: fills time out (`locator.fill: waiting for locator`) right after a working
enumeration → re-probe with `[id=...]` before concluding anything worse.

## browser_evaluate broken result channel (this session)

`browser_evaluate` failed with MCP `-32602 Invalid tools/call result` on ANY return — even
`() => 'hello'` (server emitted content-less result). Escape hatch that WORKED:
`browser_run_code_unsafe({ script })` — the script runs **in page context** (plain DOM JS; NO
`page` object, NO top-level `await`, string returns), result channel healthy, still isolated world
(zero `__reactFiber$`). All reads/verification rode this.

Transport hazard: execute-call arguments failed JSON parsing twice on scripts with regex fragments
containing quotes and one broken partial selector (`[id=...\\\\]`) — keep scripts flat, single-quoted,
no regex-with-quotes; a page-side SyntaxError aborts everything after it in the same execute.

## Widget recipes that worked (trusted clicks only)

- Textboxes: `browser_fill` by id (`#first_name`, `#last_name`, `#preferred_name`, `#email`,
  `#phone`, `#question_70998173` LinkedIn).
- Checkboxes (how-heard, 2 ack boxes, gdpr EEO consent): trusted `browser_click` on `[id="..."]`
  worked directly (no JS fallback needed).
- All selects (3 employer questions + 4 inline EEO + phone country + location typeahead):
  trusted click the field/toggle → menu renders `.select__menu` → trusted click
  `#react-select-<field>-option-N` → verify singleValue appears.
- Phone country: the `.iti__*` tree (search input + 244 `.iti__country` li) is a VESTIGE — never
  visible, `browser_fill` on it fails "element is not visible" forever. The live widget is a
  react-select with `#react-select-country-option-*` ids. GH server-renders US into the legacy shell
  but the react layer WIPES it at reconciliation → always verify singleValue presence; fill via
  option-0 "United States +1" (committed display renders "+1"). Scan
  `[id^=react-select-country-option]` AFTER opening the toggle (menu closes on outside clicks —
  open + pick without interleaved reads when possible).
- Location typeahead: click `#candidate-location` → type → pick
  `#react-select-candidate-location-option-N` (exact "City, State, United States" text).
- Resume upload: `browser_file_upload({ selector: '#resume', paths: [...] })` — id survives the
  name-strip. Post-upload `input.files` reads EMPTY (react consumed the File); the filename chip
  appearing in body text is the staging proof (same morph pattern as remix boards).
- Cover letter: the resume group's Attach/Enter-manually options VANISH after upload — the LAST
  visible "Enter manually" button is the cover letter group's. Click → `#cover_letter_text`
  textarea → `browser_fill` verbatim (dash bullets for list items). Verify length + head/tail
  canaries via run_code_unsafe.

## <employer> form answer map (for repeats)

Work-auth Yes; sponsorship No; sanctioned-countries No; gender Male; race "I don't wish to answer"
(no "Decline to Self Identify" offered — closest decline equivalent per bank); veteran
"I am not a protected veteran" (plain not-veteran, bank-consistent); orientation "I don't wish to
answer"; how-heard Indeed checkbox; both ack checkboxes consent (required → consent rule, flag the
AI-policy affirmation at handoff); gdpr demographic consent checked (required). EEO race/veteran/
orientation options enumerated live — verify exact texts per attempt, they vary by board config.
