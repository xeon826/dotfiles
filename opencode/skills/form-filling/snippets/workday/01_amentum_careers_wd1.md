# Workday candidate careers site (wd1 SPA: `<tenant>.wd1.myworkdayjobs.com/<Site>`) — <employer> fill, this cycle <tracker-row>

Proven on agent-browser MCP (fills-Helium, port 9223), <employer> "Software Engineer 1" R0176224.
Tenant: `pae` (<employer> runs it). Careers site is Phenom (`<employer-careers-domain>`) but the
Workday application lives on the wd1 careers SPA. Parked at step 3 (segmented-date blocker, below).

## Tenant topology — the doors

- Phenom page (`<employer-careers-domain>/jobs/<slug>#apply`) carries a Workday deep link
  `myworkday.com/pae/d/inst/...` under a **"Already an <employer> Employee?"** block ("Start your
  application") — that is the EMPLOYEE path. Unauthenticated hit bounces to
  `wd1-identity.myworkday.com/wday/authgwy/pae/upc/login`: "Use your <employer> Employee ID as your
  User Name". Its Forgot-Password (Username+Email → Send Code) REFUSES candidate accounts
  ("Unable to process request. Try again later." ×2, no mail either inbox). Dead end — don't retry.
- The REAL candidate door: `https://<tenant>.wd1.myworkdayjobs.com/en-US/<employer-board-slug>` (SPA).
  Candidate session lives on THIS domain (header shows the account email + "Candidate Home") and
  survives browser idle better than the myworkday.com employee tenant.
- Req lookup via the site's CXS API from page context:
  `fetch('/wday/cxs/<tenant>/<employer-board-slug>/jobs', {method:'POST', credentials:'include',
  headers:{'Content-Type':'application/json'}, body: JSON.stringify({appliedFacets:{}, limit:10,
  offset:0, searchText:'R0176224'})})` — hit has `externalPath` `/job/<loc>/<slug>_R0176224`;
  full URL = site root + externalPath; apply = + `/apply` (renders "Start Your Application" with
  Autofill with Resume / Apply Manually / Use My Last Application anchors — plain hrefs, direct
  nav works when the anchors ignore trusted clicks).
- Candidate accounts: Google-linked (Josh this cycle). Employee-gate reset cannot reach them.
  Bitwarden note-entry pattern for such accounts: `{email}` + notes "auth = Sign in with Google,
  no password" — never a guessed password.

## Wizard (6 steps): Autofill with Resume → My Information → My Experience → Application
## Questions → Voluntary Disclosures → Review

- **Resume upload**: hidden `input[type=file]` + MCP upload tool direct (no button click — native
  chooser rule). The upload CONSUMES the file: `input.files` reads 0 afterwards; staging proof =
  the "«file» successfully uploaded / «size» KB" banner. Continue = the only visible "Continue"
  button (`button.css-alx0lt` class pattern; `button` alone is ambiguous).
- **My Information**: parsed row damage — the resume HEADER name landed in Address Line 1;
  First/Last name + ZIP empty; phone + city parsed; country code (+1) preselected (Workday
  selected-value signature: option text `"«value», press delete to clear value."`). Email is
  LOCKED to the candidate-account email (display text only — the application email will be the
  account email, not the answer-bank email; flag at review). How-heard typeahead: click →
  ArrowDown mounts options → cascading sub-lists (Website → per-site list, virtualized: scroll
  the listbox `el.scrollTop = n` + re-snapshot to find entries; `glassdoor.com` was present).
  State/Phone-device: Select One dropdowns, options mount on click, commit verified via the
  dropdown button text.
- **My Experience — parse damage catalog (13 rows from a 9-item resume)**: junk rows invented
  from certifications/education (an AWS cert became a "Machine Learning Engineer – Associate" job;
  "American Council on Education" ×3, one carrying a 5,260-char description = the whole Projects
  section swallowed), roleDescriptions truncated to the first sentence, NEXT row's header
  swallowed as debris inside previous descriptions, company fields empty, one row dateless.
  Repair: per-row **Delete** buttons work via JS `el.click()` — target by content: walk up from
  the row's `[data-automation-id=formField-jobTitle]` wrapper until the container holds a
  `/^Delete$/` button (±6 parents). Refill via prototype-setter + input/change events; readback
  every field; description lengths vs resume (description-only text, header prefix excluded).
- **Education rows**: school = free text; degree = catalog dropdown (ECC resolved to "A.A.";
  **"Some College Coursework" exists** — use it for coursework entries, never force a false
  degree); fieldOfStudy free text; firstYearAttended/lastYearAttended year spinbuttons; the
  degree dropdowns work via trusted clicks + option refs.

## THE WALL — segmented date widgets + the fresh-row store-binding split

- **Segmented MM/YYYY date fields** (`dateSectionMonth-input`/`dateSectionYear-input` inner
  inputs under a `#…-display` overlay div, display pads "02/0009"): ~10 mechanisms failed or
  regressed siblings over 25 min — prototype setter, MCP type, fill tool, trusted-click+type,
  press-by-press, delayed-type (delayMs 250), segment-aware typing, CDP `keyboard inserttext`
  ×6. Typing redistributes digits across segments unpredictably ("2019" → month "20"/year "19",
  or "2009"); the widget has an internal segment pointer that selector-retargeted typing
  desyncs. ONE clean landing observed: CLI `keyboard inserttext` right after
  eval `{el.focus(); el.select()}` — worked for a start-year on the 2nd attempt, refused the
  end-year on both. With REAL seat focus (`hyprctl dispatch 'hl.dsp.focus({window="address:…"})'`
  — the 0.57 Lua API; legacy `focuswindow address:X` is a syntax error now) months typed clean
  but years still mangled. **Verdict: park + hand the dates to Josh** (30 s of human typing);
  never let a section with errors save.
- **Freshly-added rows (certs / URL row) never store-bind from automation**: setter+input+
  change (± FocusEvent-blur) writes bind the DOM but not the form store. The Save-and-Continue
  **validation error list is the store oracle** ("Errors Found: Error-From/Error-To/Error-Certification
  ×3/Error-URL") — it names exactly which fields the store lacks; use it after every fix round.
  Cert rows have no Delete affordance reachable by container walk (8 parents insufficient) —
  use **geometry matching**: enumerate `/^Delete$/` buttons, pick the one with min |Δy| to the
  row's input (<150px), JS click. Three deletes held; the section then saved past cert errors.
- The MCP **fill tool binds year/date spinbuttons** that type mangles (delivered 10/26/2024
  cleanly) but STILL not the store on fresh rows — DOM-only.

## Session hygiene

- **NEVER run env-less agent-browser CLI while an MCP fill lane is live**: my
  `agent-browser tab keep live` (also wrong syntax — parsed "keep" as a tab ref) hit a FRESH
  daemon and flipped the tab pin → `tab_gone` (fail-loud worked; the target tab itself survived).
  Re-bind = `tab_switch` back to the tab; verify `location.href` after any re-bind.
- CLI WITH the env joins the same daemon safely: `CDP=$(curl -s
  http://127.0.0.1:9223/json/version | grep -o '"webSocketDebuggerUrl": *"[^"]*"' | sed
  's/.*"\(ws[^"]*\)"/\1/'); AGENT_BROWSER_CDP="$CDP" AGENT_BROWSER_PIN_TAB=1 agent-browser
  keyboard inserttext "2019"`.
- One fill lane at a time; parallel tab reads from another session flip the pin (<employer>×<employer>).

## <employer> deltas (<tracker-row>, <tenant> wd1 `/<employer-board-slug>`, this cycle — parked at Create Account)

- **Route anchors are plain `<a>` with direct URLs** — trusted @ref clicks can
  no-op on the Start-Your-Application screen; direct-nav works:
  `…/apply/autofillWithResume`, `…/apply/applyManually`, `…/apply/useMyLastApplication`.
- **OneTrust Accept differs per tenant** — no `#onetrust-accept-btn-handler` here;
  click by text match on "Accept Cookies".
- **Invisible-overlay recipe GENERALIZED (works, 2nd tenant):** an empty
  absolute-positioned div sits EXACTLY on the Create Account submit button (this
  tenant `div.css-bt1bvy`, z-index 3; <employer>'s was `css-1n9xe37` — class names are
  per-tenant hashed, never hardcode). Recipe: loop `elementFromPoint` at the
  button center → `pointer-events:none` each blocker until elementFromPoint IS
  the button → then the trusted click binds (validation + submit behave normally
  client-side: a bad password bounced with the correct per-rule error).
- **Account-creation wedge 3rd tenant (<tenant> wd1) — PARK, never retry blind**
  (`wd12/02` doctrine): after overlay neutralization + verified-bound fields +
  correct validation behavior, the submit committed ZERO network ×2 (fetch+XHR
  armed, `net: []`), `userprofile`/CXS `userAuthenticated` stayed false, no
  captcha, no errors. Wizard rendered 8 steps (Create Account → Autofill with
  Resume → My Info → My Experience → App Questions 1 of 2 → 2 of 2 → Voluntary
  Disclosures → Review) — step-count variance is per-tenant; only the account
  POST is dead.
- **`generate({length})` alphanumeric-only hit AGAIN (3rd: <employer>, <employer>, <employer>)** —
  Workday bounced "must include a special character". Compose generator output +
  a fixed mixed-class suffix (e.g. `+ "t7Q!"`) and verify all five classes.
- Form selectors: `[data-automation-id="email"|"password"|"verifyPassword"]`,
  honeypot `[data-automation-id="beecatcher"]` (stays EMPTY), submit
  `[data-automation-id="createAccountSubmitButton"]`. MCP fill binds + readback
  verified. Vault call shape: `create_item({type: 1, login: {username, password,
  uris:[{uri, uriMatchType: 0}]}, notes})` — flat username/password args are
  rejected.

## Parked-state handoff (what Josh was told)

Step-3 state is CLIENT-SIDE ONLY until its Save succeeds — the tab must stay open (no reload:
a reload re-parses and re-mangles). Human fix list: Work Experience 7 (<employer>) dates
From 01/2019 To 07/2021 by hand; retype LinkedIn URL if the save flags it; Save and Continue →
steps 4-6. Everything else DOM-verified: 9 work rows full-text, 5 education rows (<school>
coursework ×3 "Some College Coursework" 2015, ECC A.A. 2011 + General Studies, ACE coursework
2025), 3 certifications re-added (AWS ML Eng – Associate 4/11/25, Databricks ML Professional
4/29/25, ML-Python 10/26/24 — the parse dropped them; the lead-form/Certs Add re-add pattern:
click section Add, free-text name + M/D/Y issued date), LinkedIn URL row.
