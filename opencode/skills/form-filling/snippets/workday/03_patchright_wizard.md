# Workday wd1 wizard resume on the PATCHRIGHT surface — <employer> <tracker-row>, this cycle

Proven end-to-end this cycle: sign-in → autofill → 6-step wizard → Review (parked, Submit armed
untouched). Patchright MCP surface (`tools.patchright.*`, Patchright driver + real Chrome channel,
profile `~/.config/patchright-fills`, headed, persistent). Attestation gate class (snippets/workday/02)
confirmed ARMED for sign-in AND every wizard save.

## Sign-in (agent-side, PROVEN)

- Wizard entry `/apply/autofillWithResume` bounces unauthed users to step 1 (Create Account) with a
  form-level "Already have an account? Sign In" BUTTON (non-anchor; both header and form buttons match
  /^sign in$/i — pick the form-level one by walking parents for "already have an account" copy).
- Fill `[data-automation-id=email]` + `[data-automation-id=password]` via `browser_type` (per-char,
  verify:true), honeypot `beecatcher` stays EMPTY → click the form-level Sign In button → POST
  `/en-US/<employer-board-slug>/login` → GET `userHome` → authed. Sign-in gate ARMS on patchright (was
  "untested" in 02).
- **Stale-clone trap on the account step:** a Sign-In toggle click can leave TWO sign-in form copies
  mounted (filled clone + empty live copy, both "visible"). Fill+submit on the clone = 0 requests.
  Detector: `querySelectorAll('input[data-automation-id=email]').length` > 1 + top copy empty.
  Recovery: **reload** (nothing wizard-side saved yet) → clean single form → redo. Sign-in POST then
  fires.
- Creds: this workspace's KeePassXC MCP `get_logins` returns a PROSE status string ("Found 1 …"),
  NOT JSON creds. Use Bitwarden: `list({type:"items"})` → walk back from the name for the uuid →
  `get({object:"username"|"password", id})`.

## Network submit-proof (patchright mechanics)

- `browser_network_requests({activeOnly:true})` returns `[]` ALWAYS (in-flight filter) — the empty
  array is NOT evidence of anything. Baseline/diff with default `{}`; count via `/"id":"/g` matches,
  diff via parsed ids > baseline. (Monitor validation: any in-page fetch to a real endpoint appears.)
- Save-and-Continue arms: PUT `…/package/<id>/validate` + per-field POSTs (`name`, `address`,
  `phonenumber`, `source`, `previousworker`, `workexperiences`×2, `educations`, `skills`,
  `webaddresses`, `resumeattachments`) + `initialize`. Sign-in arms: POST `/en-US/…/login`.

## Widget mechanics on patchright

- **`browser_type` APPENDS on prefilled fields** (no clear param). Repair pattern that always bound:
  `browser_press_key({key:"Control+a", selector})` → `Backspace` → `browser_type` → readback. Same
  call shape for inputs AND textareas; multi-line description text with real `\n` types clean.
- **Segmented MM/YYYY date widgets — segment POINTER, not focus.** `browser_type` into a segment
  redistributes digits ("2019" → year "19" + "2" leaking into month). The widget routes digits by its
  INTERNAL pointer (activeElement), NOT the DOM-focused input. Repair: trusted-click ANY segment of
  the field → `browser_press_key({key:"ArrowRight"})` moves the pointer (activeElement follows) →
  per-char `browser_press_key({key:"2"})` etc. → digits land in the POINTED segment. ArrowDown
  decrements month (2→1). Month may auto-advance to year after one digit (inconsistent — verify
  activeElement). Readback after every segment.
- **Per-render widget hydration-crash wedge (NEW — deterministic, not race):** a dropdown renders as
  a BARE DOM node — clicks report ok, `aria-expanded` never flips, options never mount. Keyboard
  (focus+ArrowDown/Enter), JS `el.click()`, ref-click (via snapshot), parity-click all fail.
  `browser_run_code_unsafe` (MAIN world) confirms: no `__reactFiber$`/`__reactProps$` on button OR
  ancestors ≤20 hops (this build exposes no fibers on ANY widget — working widgets fire via root
  event delegation; the wedged one's delegation is dead = hydration crash for that component).
  Seen: sponsorship (render 1), related (render 2), gender (renders 3/4/5 — never hydrated).
  Recovery ladder: (a) in-call retry-scan ×5 after open; (b) two-call open→scan (inter-call gap);
  (c) mid-wizard RELOAD — re-renders the page (the same widget may hydrate; gender never did).
  If the field is required-marked but the SERVER takes the step without it (see below), parking at
  Review with "No Response" is legitimate.
- **Client-only validation on dead widgets:** the Voluntary-Disclosures save PASSED with the
  required-marked gender dropdown unanswered — the widget never hydrated so its client-side
  required-check never ran, and the server accepts the step (the page text itself: gender voluntary,
  refusal = no adverse treatment). Review then renders the field as "No Response".
- **Options mount late:** in-call retry-scan (open → up to 5 scans) catches most; some need the
  NEXT call's gap (two-call pattern: open in one call, scan+pick in the next). A self-close race
  exists: aria-expanded reads null right after a successful open — scan a beat later instead of
  re-clicking (re-clicks toggle open/closed by parity).
- **Option wording varies per widget:** bare `Yes`/`No` on some, prefixed `Yes: Previously
  Interviewed` / `No: Have not interviewed before` on others — match `/^yes/i` `/^no/i`, never
  exact-only (exact-only scans silently miss prefixed options).
- **Dropdown ids are content-stable** across reloads (`primaryQuestionnaire--<qhash>`,
  `personalInfoUS--ethnicity`, `source--source`) but option ids are per-mount — always dump-and-pick,
  never reuse cached option ids. Digit-leading ids need `[id="…"]` selectors.

## This tenant's wizard shape + parse damage (<tenant> wd1, <req-id>)

- Route: CXS searchText resolves externalPath → `/job/…/apply/autofillWithResume`. Authed entry
  merges Create Account away: **7 steps**; after any reload the wizard re-enters at step 1 of **6**
  (My Information) with all saved values rendered — walk forward with Save-and-Continue ×N through
  completed steps (each re-save is a clean PUT/POST set).
- Autofill parse damage (16 rows from a 9-row resume): first-sentence-truncated descriptions;
  next-row headers swallowed as debris INSIDE previous descriptions; companies/titles dropped on 6
  rows; an invented career-break row; AWS cert parsed as a "Machine Learning Engineer – Associate"
  JOB; ACE coursework parsed as company rows; one 5,060-char glue row; <employer> desc inflated
  580→919 with Projects content; <employer> row left DATELESS. Repair: bottom-up row-scoped
  deletes (climb from the row's `formField-jobTitle` anchor to the container holding exactly ONE
  /^Delete$/i button, tag, trusted click, verify count), then clear+retype titles/companies/
  descriptions from resume source text, dates via the segment-pointer recipe. Parsed rows' date
  segments (month+year) survive intact where populated — never touch them.
- Education: tenant degree catalog = HS/GED/A.A./A.S./B.A./B.S./M.A./M.S./JD/PhD/MBA/MPA/MCA/MEd —
  NO coursework option (per-tenant variance re-confirmed). Degree-less coursework rows → DELETE and
  let the resume PDF carry them (no-false-degree doctrine). Parser truncated school names ("University
  of Missouri") — moot after deletion.
- "How Did You Hear About Us?" = FLAT 67-option list on this tenant (Glassdoor present).
- Education rows on this tenant have NO date fields at all.
- Voluntary Disclosures = ethnicity + gender dropdowns (`personalInfoUS--…`) + ONE required T&C
  acknowledgment checkbox (covers the SMS disclosure text; no separate SMS opt-in checkbox). No
  veteran/disability sections on this tenant. Ethnicity decline option = "Do not wish to declare
  (United States of America)".
- Review forward render carries FULL role descriptions (no clamping on this tenant), staged resume +
  CL banners with sizes, Websites auto-populated from the resume (personal website per application_context), Submit armed.

## Proven-vs-failed (patchright + wd1 wizard)

Failed (never retry): `browser_type` into segmented date widgets (digit redistribution); keyboard
open (ArrowDown/Enter) or JS/ref/parity clicks on a hydration-crashed widget; `activeOnly:true` as
an evidence source; exact-only Yes/No option matching.
Worked: per-char `browser_type` everywhere else; press_key Ctrl+A/Backspace clear-then-type;
segment-pointer date repair; mid-wizard reload as the wedge/universal recovery; row-scoped delete
walk; bottom-up deletes before refills.
