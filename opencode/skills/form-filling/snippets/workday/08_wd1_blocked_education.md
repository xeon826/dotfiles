# <employer> wd1 lane (<tenant>, <req-id>, this cycle — parked MID-FLOW at education block)

Surface: `tools.patchright.*`, real Chrome channel, profile `~/.config/patchright-fills`,
headed. Ref-style selectors (`e39`) do NOT resolve on `browser_click` — CSS/DAI selectors
only. `browser_take_screenshot` param is `path` (not `fileName`).

## Tenant map (<employer>.wd1.myworkdayjobs.com/corporate-careers)

- CXS search: `POST /wday/cxs/<employer>/corporate-careers/jobs` (works, also liveness oracle).
- Posting → Apply anchor dai `adventureButton` (href = `/apply`) — navigate href directly.
- Start-Your-Application chooser: `autofillWithResume` / `applyManually` /
  `useMyLastApplication` are ANCHORS (dai, role=button) — plain `a[data-automation-id=…]` clicks work.
- Wizard: 7 steps pre-auth → 6 post-auth (<employer> pattern). Steps: My Information /
  My Experience / My Work Availability / Application Questions / Voluntary Disclosures / Review.

## Create-account + sign-in on patchright (3rd + 4th tenant proof)

- Create-account: dai `email` / `password` / `verifyPassword`, honeypot `beecatcher` (name=website)
  stays empty, REQUIRED consent checkbox dai `createAccountCheckbox` → check, submit
  dai `createAccountSubmitButton`. browser_type per-char for credential fields (<employer> recipe).
  Arms fully agent-side — proof: POST `/en-US/corporate-careers/register` → 303, then
  `userprofile` fetch returns candidate (emailAddress/candidateId/hasPassword).
- Sign-in submit ALSO arms on patchright (first proof this lane): `signInLink` toggles
  the panel, same field DAIs, submit dai `signInSubmitButton`. Anonymous
  userprofile = re-auth needed; authed = candidate email.

## My Information (step 1)

- No email field (account email implicit). Fresh account = EMPTY prefill (<employer> profile
  prefill did NOT reproduce — no candidate profile exists yet).
- how-heard `source--source`: FLAT 18-option catalog, NO Glassdoor (<option-value> substitution
  precedent) → commit "Other"; NO detail field mounts. Chip verify = source button label.
- previously-worked radios: raw ids `xa2u8/xa2u9` (true/false), native radio binds via el.click().
- `phoneNumber--countryPhoneCode` = multiselect typeahead (placeholder "Search") ALREADY
  bound from country selection — chip proof "1 item selected, United States of America (+1)".
  A fill writes only the search BUFFER (reads back "") — clear the buffer, never "fix" the chip.
- Phone re-renders formatted "<phone-formatted>" after re-entry (step values persist server-side
  per saved step).

## My Experience (step 2) — the heavy step

- 3 add-buttons share dai `add-button` → `:nth-match(button[data-automation-id="add-button"], N)`
  (1=work, 2=education-area, 3=certs-area). Row ids unpredictable (280→324→…→714) AND
  REGENERATE on re-renders — re-derive per fill with SPLIT-BASED id math
  (`i.id.split('--')[0]`), never regex (backslashes mangle in large Code Mode programs —
  cost 29 min of 30s fill timeouts on nonexistent ids once).
- 9-row refill proven end-to-end ×2 (initial + post-crash): jobTitle/companyName via
  browser_fill, segmented MM/YYYY via browser_fill ("08"→"8"), roleDescription textareas
  via browser_fill byte-exact (766/766, 1562/1562, … 9/9), currentlyWorkHere el.click() hides endDate
  (endDate inputs REMOVED from DOM — ABSENT readback is correct).
- Resume upload dai `file-upload-input-ref` — browser_file_upload needs EXPLICIT
  `selector` ("Provide exactly one of selector or ref"); chip + "Successfully Uploaded!" +
  `button[data-automation-id="delete-file"]` count 1 = staging proof (no double-fire here).
- Education: school typeahead catalog 100% DEAD on this tenant ("No Items." for every
  query: "East Central", "Other", "University"; per-char real typing doesn't help;
  the placeholder's documented escape hatch "Other - School Not Found" is itself absent
  from the dead catalog). The education row has NO Delete button (enumerated all visible
  buttons by y — work rows carry Deletes, education does not). School is REQUIRED
  ("The field School or University is required and must have a value." — persists even
  with free text in the input: multiselect DOM value ≠ bound state). <employer>
  leave-empty precedent does NOT hold here. Degree select-one DOES work: options mount
  in aria-controls listbox (`li[role=option]`); catalog has no apostrophes ("Associates").
  Lane parked at this block.
- Skills typeahead also dead ("No Items." for "Python") — escape-hatch skip, coverage 0.
- **MID-FLOW BOUNCE HAZARD: the wizard once ejected to the Start-Your-Application
  chooser after a Save-and-Continue (auth session dropped; userprofile → anonymous).
  Re-login restored step 1 (server-side) but step 2 was CLIENT-SIDE ONLY — all 9 rows +
  attachment state lost, full refill required. After ANY bounce: assume unsaved-step
  data is gone; re-verify before trusting.**
- Section saves fire on step WALKS too (Save-and-Continue from step 1 re-POSTed
  name/address/previousworker) — an empty walk-through can COMMIT empty section state.

## Widget mechanics (this tenant)

- Menus (degree select-one) auto-close between eval roundtrips — open-and-pick must be
  ONE in-page async IIFE (click → in-page await ~700ms → scoped scan → pick → label
  verify). Bare id-click after a roundtrip gap hits MISSING.
- Dropdown open lists: state 61 options, how-heard 18, degree 8 — scope by aria-controls.
- `browser_file_upload({selector, paths})`; screenshot `{path, fullPage, scale}`.

## Proven vs failed

**Worked:** browser_fill everywhere (text, textareas, MM/YYYY segments); nth-match Add
clicks; li[role=option] picks scoped by aria-controls; in-page-async open-and-pick;
one-call resume upload; create-account + sign-in submit arms on patchright; CXS liveness.
**Failed (never retry):** ref-style selectors on browser_click; fill-only typeahead
mounts (click+ArrowDown ladder needed, then per-char type); school catalog revival
(6 mechanisms); free-text school bind (blur doesn't commit); education-row delete
(no control rendered); **Delete buttons located by ancestor-walks — one deleted a
FILLED work row (the walk climbed from education into the work section and clicked the
first Delete in DOM order); always enumerate all delete buttons with y-positions and
verify the owning section before clicking**; regex `\d` in inline browser-eval strings
from large Code Mode programs (split-based id math instead).

## RE-WALK (2026-12-11, row 574 re-dispatch — same tenant, same req)

- **Parse-era rows persist server-side.** Re-entry via useMyLastApplication showed all
  9 work rows + resume chip ("Successfully Uploaded!") already on screen — these are the
  AUTOFILL-PARSE rows from account creation (stale old-resume prose, e.g. "owner of DDX
  Assist"), NOT the 12-10 manual fill (that was client-side and lost as recorded). So a
  resumed draft = verify-and-REPAIR in place, not refill: rewrite roleDescription
  textareas via browser_fill (tag first: data-ab-row=N on all textareas in one eval,
  then fill `[data-ab-row="N"]`), 9/9 byte-exact verified by length+head+tail.
- **Degree select-one recipe (proven):** the visible control is a BUTTON
  (aria-label "Degree … Required") with a HIDDEN backing input — trusted click on the
  button opens the menu but it auto-closes across MCP roundtrips; the commit is ONE
  in-page IIFE: `btn.focus(); btn.click()` (plain el.click() on the BUTTON works —
  clicking the hidden input does nothing), await 900ms, scan `[role=listbox]`
  `[role=option]`, exact-text pick, verify button aria-label flips
  ("Degree Associates Required") + backing input carries the catalog id.
- **School typeahead STILL DEAD (unchanged):** menu mounts only via trusted
  browser_click + browser_type + browser_press_key ArrowDown executed in ONE execute
  program (inter-call gaps of seconds close it; same-execute gap ~ms survives).
  "East Central" → "No Items.", "Other" → "No Items." (hatch still absent).
  Synthetic per-char prototype-setter input events fire ZERO catalog requests
  (in-page fetch/XHR instrumentation captured nothing) — only real typing triggers
  the search. 3 fresh mechanisms this walk, same conclusion: park-blocked, browser
  stays OPEN (client-side edits die on close).
- **Never delete+re-upload the resume chip mid-flow when the section can't save** —
  the chip is server-side state; delete may POST immediately while the re-upload stays
  client-side → a bounce loses the attachment entirely. Byte-diff between the chip's
  upload and today's staged export is a render-timestamp artifact of the same clone;
  swap only after the section saves.
- Repair source: clone bullet lines extracted programmatically (split on '<li', cut to
  first '>', stripTags, entity decode, '- ' prefix, join real newlines) — never
  transcribe HTML by hand; verify lengths head+tail after every browser_fill.

## CATALOG VERDICT (2026-12-11 06:48, definitive — tenant reference-data dead)

- **Root cause found: the school catalog is an EMPTY ARRAY server-side.**
  `GET /wday/calypso/cxs/jobapplication/schumacher/schools` → 200 `[]` (resource-timing
  shows the widget fetches the FULL catalog once at step mount, then filters
  client-side — why typing fires zero requests and every query shows "No Items.").
  All 11 query-param variants (`?searchText=` East Central College/East Central/Central/
  University/Other/a, `?q=`, `?query=`, `?name=`, `?filter=`, `?limit=`) → 200 `[]`.
  POST base → 400 HTTP_400. The "Other - School Not Found" hatch is itself a catalog
  entry — absent because the data is empty. **Unfillable by anyone, agent or human.**
- **Contrast proof the service/widget work:** sibling endpoint
  `/values/educations/degrees?country=<id>` returns a populated 8-entry catalog
  (No Degree/GED/High School/Associates/Bachelors/Masters/…) — Associates committed
  from it. Only the schools reference table is empty (tenant config gap).
- **Capture gotcha (cost one false negative):** patchright browser_evaluate runs in an
  ISOLATED world — fetch/XHR patches there never see main-world app traffic (netlog
  read empty while requests were actually flying). Authoritative capture = 
  `performance.getEntriesByType('resource')` (browser-level, world-independent,
  includes pre-instrumentation history). Evidence: `.staging/scp-health/catalog-netlog.json`.
- **Phase-3 (ydotool OS typing) correctly skipped:** the widget is load-all-then-filter —
  there is no server round-trip for OS-level typing to trigger; CDP trusted per-char
  typing is DOM-indistinguishable from OS input. Menu mounted fine ("No Items." for
  full exact string) — the widget works, the data doesn't.
- Park-blocked FINAL on this tenant pending tenant-side fix / recruiter email / req
  skip. Browser left open (client-side step-2 state intact: 9/9 descriptions +
  Degree=Associates + resume chip). Screenshots: noitems-{east-central-college,other,
  university}.png + verdict-park-state.png.
- **(2026-12-11) Recruiter route is now the DEFAULT action on this verdict** — playbook
  section "Workday unfillable-field fallback — recruiter route": diagnose (this ladder),
  find the req's LinkedIn job-poster (snippets/linkedin-lookup/01), draft Josh's
  template, park at pre-send with resume attachment for Josh (snippets/linkedin-dm/19).
