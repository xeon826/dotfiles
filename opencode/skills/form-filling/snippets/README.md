# Form-Filling Snippet Library

**Surface note (2026-11-29): fills moved to agent-browser (headed, `jobapps` restore
session) — snippets below are `browser_exec` Python cells from the browser-harness era,
kept as fallback-surface reference. New snippets go in as agent-browser command
sequences; port a cell when you re-prove its recipe on agent-browser.**

Legacy snippets run inside `browser_exec` Python cells (browser-harness MCP) where
these helpers are pre-imported: `js`, `type_text`, `press_key`, `click_at_xy`,
`page_info`, `cdp`, `upload_file`, `capture_screenshot`, `wait_for_load`,
`scroll`, `activate_tab`. Load a snippet with:
`exec(open("<path>").read())` or paste the cell body.

## Layout — organize by form kind

- `common/` — works on any web form (React SPA, ATS, portal)
- `wd5/` — Workday "Next Step" application flow (`*.wd5.myworkdayjobs.com`, 5-step wizard)
- `dayforce/` — Dayforce HCM Candidate Portal (`jobs.dayforcehcm.com/<co>/CANDIDATEPORTAL`; AntD form, JS-event-only surface)
- `appone/` — AppOne (apply.appone.com, Paychex-powered; Angular kui-* custom elements, 3-step wizard)
- `indeed/` — Indeed smartapply (smartapply.indeed.com; Mosaic widgets, preflight/questions/review modules)
- `linkedin-dm/` — LinkedIn messaging overlay / InMail compose (iframe-scoped composer, insertText recipes)
- `ashby/` — Ashby (jobs.ashbyhq.com; aria-pressed toggles, exact-commit typeaheads)
- Add one folder per ATS/vendor as encountered (`greenhouse/`, `successfactors/`, ...)

## Index

| Snippet | Use on | Purpose |
|---|---|---|
| `common/00_page_state_scan.py` | any | visibilityState, required-but-empty fields, error alerts, footer buttons |
| `common/01_inputs_inventory.py` | any | dump every visible input/textarea (tag, DAI, type, value) to reconstruct rows |
| `common/02_trusted_field_fill.py` | any | focus + select-all + trusted typing + blur + read-back verify for any field |
| `wd5/03_row_clone_scrub.py` | wd5 | wd5 renders each row TWICE (stale uncontrolled clone) — scrub both copies |
| `wd5/04_row_reconcile_template.py` | wd5 | company-keyed fix table (titles/months/descriptions) driven from a resume JSON |
| `wd5/05_select_one_map.py` | wd5 | map each Select One widget to its full question text (skip header dropdowns) |
| `wd5/06_select_one_answer.py` | wd5 | open a mapped select, click the target option, verify chip |
| `wd5/07_file_upload.py` | wd5 | delete stale resume chip (scoped `delete-file` btn) + `upload_file` + size fingerprint |
| `wd5/08_save_and_continue.py` | wd5 | footer Save-and-Continue click + post-transition step confirmation |
| `wd5/09_month_spinbutton_fix.py` | wd5 | MM/YY date fields — PROVEN recipe (click + per-char keys) + failure record |
| `wd5/10_row_rebuild_after_wipe.py` | wd5 | rebuild work section after a full-replacement wipe (Add → fill → sync clones → date post-pass) |
| `dayforce/11_antd_select_pick.py` | dayforce | AntD Select picker — synthetic-mousedown open, type-to-filter (virtual list), exact click, display verify |
| `dayforce/12_cdp_file_upload.py` | dayforce | CDP `DOM.setFileInputFiles` via getDocument/querySelector; chip + Replace-button = staging proof (input.files reads EMPTY) |
| `dayforce/13_js_click_and_apply_flow.py` | dayforce | JS-level button clicks (trusted input ignored), apply flow, radio groups by form-item label |
| `dayforce/14_reender_wipe_recovery.py` | dayforce | re-render wipe detection/refill, add-row id enumeration, back-nav committed-review verification |
| `appone/15_kui_click_and_upload.py` | appone | kui-* light-DOM-child clicks (shadow slot pass-through), CDP hidden-file-input uploads, Angular native-setter fills |
| `indeed/16_mosaic_widget_recipes.py` | indeed | Mosaic widget ladder — radio input.click(), combobox 4-event open + option pick, native-setter text, blur+trusted Continue; failed-methods ledger |
| `indeed/17_resume_identity_check.py` | indeed | staged-resume identity via `_initialData` contentHash vs local sha256 + thumbnail decode; catches same-filename wrong-resume staging |
| `linkedin-dm/18_linkedin_messaging_compose.md` | linkedin | messaging-overlay compose + send: iframe-scoped contenteditable, insertText newline-expansion fix, verify-before-send checklist, post-send unmount proof |
| `greenhouse/18_react_select_fiber.py` | greenhouse (new remix-css UI) | react-select commit via React fiber props.onChange — no menu; async fields via direct loadOptions call; fabricated-option commits; readback doctrine + failed-methods ledger |
| `greenhouse/19_chunked_b64_upload.py` | any (cdp broken) | in-page upload without CDP — chunked b64 (≤40KB) → File → DataTransfer → input.files + change event; byte-size + chip = proof |
| `greenhouse/20_gh_remix_answers_store_fix.py` | greenhouse (new remix-css UI) | MANDATORY follow-up to 18 — answers-store dispatch (useState hooks: answers keyed w/ first_name + errors map) + errors-map clear; store contract = STRINGS (option.value.toString()); Submit-time validation reads the store, not displays |
| `ashby/01_typeahead_enter_commit.py` | ashby | exact-commit typeahead: full-string filter collapses list, first option pre-highlighted — Enter ONLY (ArrowDown advances to the WRONG option; coordinate clicks on options don't commit) |
| `lever/01_card_inventory.py` | lever | server-side question inventory from static HTML — card JSON payloads (value attr BEFORE name), decode → questions/options/required without the browser |
| `lever/02_fill_batch.sh` | lever | agent-browser fill batch: name-attr bracketed CSS selectors, radios/selects/uploads, location auto-normalize; hCaptcha submit-gate handoff |
| `wd5/11_agent_browser_silent_drop.md` | wd5 (agent-browser era) | silent-drop doctrine — MCP fill writes DOM but does NOT bind (rows vanish at Save); trusted-keystroke recipes (click+Ctrl+A+type, date segments), per-save touch-all-rows, CLI upload, 2-level multiselect, tab-drift guard, account-creation mail hazard |

## Hard-won constraints (read before editing snippets)

- **visibilityState:hidden silently drops wd5 form submits** — tab must be foregrounded (`activate_tab()`) before any submit click. Background-tab clicks no-op with zero network activity.
- **Never move secrets or big blobs through `js()`** — the harness line-protocol chokes on very long single-line strings (~200KB b64 broke it). Use `upload_file(selector, path)` for files; `cdp()` rejects session-scoped domains (`Input.*`, `DOM.setFileInputFiles` → sessionId error).
- **Native-setter (JS value assignment) does NOT persist through wd5 Save** on textareas — use trusted typing (focus + select + `type_text`). EXCEPTION: `type_text` itself fails on wd5 date spininputs (see ledger) — dates need click + per-char `press_key`.
- **Scroll/reflow invalidates cached coordinates** — re-derive rects via `js()` immediately before every `click_at_xy`.
- **Verify via the forward Review render only** — back-re-entry renders of wd5 sections are untrustworthy.
- **wd5 renders each row's fields twice and BOTH copies SAVE as separate rows** — a 10-row section became 20 Review rows. Sync every DOM copy, then expect to dedupe.
- **Deleting rows + section save can WIPE the whole section** (full-replacement drop) — after any row surgery, verify the Review render immediately; rebuild per `wd5/10` if wiped.
- **`upload_file` can double-fire on wd5** — one call produced two identical resume chips. Count `button[data-automation-id=delete-file]` after every upload; delete extras (scoped, fresh coords).

## Proven vs failed ledger (Allstate wd5 R37059 fill, 2026-11-28)

**Worked:** `upload_file` (with post-count), question-scoped Select One mapping + exact-option clicks, clone-scrub both copies, mark-row (`dataset.x`) targeted trusted fills for title/company/desc/current-flag, Add-button scoping by heading walk, per-scoped-Delete dedupe, forward Review render verification.

**Failed (do not retry):** `type_text` into wd5 date spininputs — silently ignored (value stuck at the "2012" default even pre-blur while focused); js value-setter + synthetic events on wd5 (reads back ok, Save drops it); ~200KB base64 through `js()` (harness line-protocol crash); `cdp()` for session-scoped CDP domains (`sessionId` error); ancestor-question-text chip anchors for verification (shared containers + the "Errors Found" panel quoting question text match the WRONG button); treating non-rendered DOM clones as inert (they save as rows).

## Proven vs failed ledger (Greenhouse remix-css UI, Coinbase 8238630 fill, 2026-11-29)

**Worked:** fiber `props.onChange(option)` direct commit for ALL react-selects (static + async + fabricated `{label,value}` for out-of-catalog school names); `props.loadOptions(q)` direct call for async typeaheads (returns `{options, hasMore, additional}`); chunked-b64 DataTransfer upload (byte-exact, chips render); fiber `props.value` readback as authoritative truth; search-buffer clear (setter('') + input) to reveal the committed label; re-commit for EEO fields after conditional re-renders (race select mounts/unmounts).

**Failed (do not retry):** native-setter + input into select__input (text DUPLICATES in the buffer, menu stays closed); click_at_xy on the control (focus only, aria-expanded stays false); synthetic mousedown/mouseup/click on .select__control (isTrusted-gated, ignored); synthetic KeyboardEvent ArrowDown (ignored); **cdp() on browser-harness this session: sessionId error on ALL domains including DOM.\*** (contradicts dayforce/12's same-day "DOM.* works" note — surface regressed or is session-dependent; DataTransfer is the fallback). Fiber openMenu via control onMouseDown worked on country but NOT location — don't rely on menu-opening at all, commit via onChange.

**Submit-rejection incident (post-fill, fixed in-place):** fiber commits display values but do NOT reach GH's authoritative answers store (a useState hook on the form component; sibling hook holds the validation errors map). Josh's Submit flagged ALL 12 question selects "This field is required." while every control displayed its value. Store contract = STRINGS (Field normalizer: `option.value.toString()`); committing raw option objects via the form-level handler bypasses the normalizer and stores objects. Fix = dispatch a corrected spread onto the answers hook + dispatch {} on the errors hook (`greenhouse/20`), then verify `[class*="--error"]` count 0 + `aria-invalid` count 0 + labels intact. Lesson: fiber-readback ≠ store truth on this UI — always run the store fix before any Submit handoff.

**Dispatch-path lesson (2026-11-29 Affirm #175, agent-browser on real-Helium):** direct `ansNode.memoizedState = fixed` write read back correct but was CLOBBERED by the next re-render (any change event triggers one — e.g. later fills' change events) — Josh's Submit flagged the six required selects "not populated" while every control displayed its value. ALWAYS dispatch via `ansNode.queue.dispatch(prev => Object.assign({}, prev, fixes))` (+ errors hook `dispatch(() => ({}))`); re-verify store keys after any later DOM interaction. Second Submit went through clean.

**Refill additions (same night, code-email dead-send → reload → full refill):** (1) **Location widget (za) has NO loadOptions** — options come from a `br` client (provider `pelias`, `window.ENV.LOCATION_CONTROL_BASE_URL` + `_API_KEY`); typing does NOT populate options. Working path: commit a fabricated display option through the level-8 `onChange`, and write the authoritative values in the finale dispatch — `location` (placeName string), `latitude`/`longitude` (real coords via direct fetch `{base}v1/search?api_key=KEY&text=...`, pelias GeoJSON), `country_short_name` ('us' lowercase). (2) **EEO lives in the MAIN answers store**: `veteran_status` stores catalog value ('1' = not-protected veteran), `race` '8' = "Decline To Self Identify"; race select mounts only after the gender/hispanic/veteran commits — re-scan then commit live. (3) Phone handler normalizes to E.164 ('+13145271651'). (4) Uploads: change event → Files land in the store (`resume`/`cover_letter` keys hold File objects, preserved by spread) + chips render + file inputs MORPH AWAY from the DOM (absence = staged proof). (5) The 8-char email-code gate: a dead server-side send can orphan the flow — reloading the embed URL destroys the client-state code screen and returns the blank form; refill + resubmit fires a fresh code.

## Proven vs failed ledger (MoneyGram Dayforce req 677 fill, 2026-11-29)

**Worked:** JS-level events everywhere (trusted CDP clicks AND keystrokes both inert on this ATS — `el.click()` + synthetic `MouseEvent("mousedown")` carry the whole flow); AntD Select picker with toggle-aware open + type-to-filter (virtual list makes off-screen options unclickable); CDP `DOM.setFileInputFiles` via getDocument/querySelector (UI chip + Replace-button morph = staging proof; `input.files` reads EMPTY after success — AntD clears it); back-nav committed-review grep as the optional-field verification; re-fill + immediate-advance after every wipe.

**Failed (do not retry):** trusted `Input.dispatchMouseEvent` clicks at verified coordinates (cookie Accept, Apply — all inert, `elementFromPoint` confirmed the right target under the cursor); trusted `dispatchKeyEvent` typing (dropdown never mounted); empty-filter dropdown open (0 options); exact-click on unfiltered long lists (rc-virtual-list renders only visible rows); `Runtime.evaluate` + `DOM.requestNode` for upload targeting ("Could not find node with given id" — use the document-root querySelector path); blind next-index assumptions after Add (row counter jumps — enumerate ids); leaving the ack checkbox unverified across re-renders (client-side, resets).

**Gotchas:** "Apply without an Account" = no account, no server-side draft — browser death pre-Submit is a full re-fill. The resume parser seeds work-history rows AND clobbers personal fields (address1 got "SENIOR SOFTWARE" from the resume title). The Submit step renders NO review — review lives on back-nav. Form row names can be parse-truncated ("Time Tracker 365 (Unique Pool Management)" → "Time Tracker"). Phone input self-normalizes (strips dashes) once its hidden country-code select is set — a phone-country AntD select hides INSIDE the phone form-item (`rc_select_N` id, sets `mobilePhoneCountryCode`).

## Proven vs failed ledger (NQS AppOne fill, 2026-11-29)

**Worked:** light-DOM-child `el.click()` on kui-* hosts (host.querySelector('button') || last child); SLOT pointer-sequence dispatch for dialog OK; CDP `DOM.setFileInputFiles` via getDocument→querySelectorAll on the two hidden file inputs (chips on step 1 = staging proof; `input.files` reads [1,1] after set); native-setter + input/change/blur fills on all text inputs (Angular); row reconciliation by resume comparison (11 parsed rows → 10 truthful + 1 neutralized-empty); education degree dedup within the 50-char limit; per-name-indexed reference row fills via Add-reference clones.

**Failed (do not retry):** native `button`/label queries on this ATS (controls are kui-* custom elements — zero matches); clicking the kui-button HOST `el.click()` alone (silent no-op — the shadow slot swallows it; click the light-DOM child instead); values containing parentheses or slashes (charset validator rejects — "Software Engineer (Independent)", "HealthyMe AI / Fraction" both threw "Invalid value"); degree strings over 50 chars ("Managerial Applications of Object-Oriented Programming I" — "Invalid value. character limit").

**Gotchas:** NO review step — step-3's forward button IS Submit, so agent verification must be complete BEFORE the button; landing JD page shows zero fields (flow starts at the hidden header Apply); SMS consent arrives pre-CHECKED; LinkedIn arrives empty; the parser substituted a WRONG company name ("One Main Financial" for One Source Financial) — always reconcile company strings against the resume, not just shapes and dates; wizard state persists server-side per step ("Saving documents" → "Documents saved" indicator).

## Proven vs failed ledger (SentiLink Ashby fill, 2026-11-29)

**Worked:** chunked-b64 DataTransfer upload of the required `#_systemfield_resume` (byte-exact 155,568 B, Replace button = staging proof; cdp() DOM.* sessionId-broken AGAIN this session — greenhouse/19 recipe reused verbatim); Yes/No aria-pressed toggles via trusted `click_at_xy` on the button center; native radios/checkboxes bound with plain JS `input.click()` / `label.click()`; radio targeting by positional mapping INSIDE name-groups after verifying group sizes (3 gender / 8 race / 3 veteran — option order matches the DOM dump); typeahead exact-commit via full-string filter + Enter only (`ashby/01`); ALAN human-check = plain textarea fill; "red border on a filled field" was focus styling, not an error — blur another field and re-screenshot before diagnosing.

**Failed (do not retry):** JS `el.click()` on Yes/No toggle BUTTONS (aria-pressed stays false — isTrusted gate; trusted coordinate clicks required); ArrowDown+Enter on the typeahead after typing (typing already auto-highlights option 1 — ArrowDown advances and Enter commits option 2; took "Saint Petersburg, Pennsylvania" over the exact "St. Petersburg, Florida, United States"); trusted coordinate click on the option rect (dropdown closed with no commit); radio label resolution via `closest('label')` (returns empty text — inputs sit in hidden wrappers; use name-group positional mapping instead); **value-setter fill of the ALAN human-check textarea** (DOM readback showed committed text but Ashby's React state never bound — Submit flagged the field EMPTY; human retype through real keystrokes bound it and the resubmit passed; treat Ashby required textareas like wd5: trusted keystrokes only, DOM readback ≠ bound state).

## Proven vs failed ledger (AppFolio Ashby fill, 2026-11-29 — input-routing-death session)

**Worked:** routing probe FIRST (capture-phase mousedown/keydown listeners + one test mouse + one test key event → probe stayed EMPTY = both trusted surfaces dead; `snippets/ashby/02`); text fields = JS `el.focus()` + `el.select()` + `type_text` (insertText routed fine even when keyEVENTS didn't; ctrl+A via dispatchKeyEvent did NOT select — JS `.select()` is the reliable clear-then-type); ALL 6 aria-pressed Yes/No toggles + the location-typeahead option commit via React-fiber `props.onClick({preventDefault(){},stopPropagation(){}})` on the target element (option = the `aria-selected="true"`/`_active_` one; success signature = full option string in input + listbox unmounted); native radios via `input.click()` (checked-state verified per name-group); uploads via CDP `DOM.setFileInputFiles` with per-node `DOM.describeNode` id matching (depth=1 getDocument nodes carry NO attributes — describe each nodeId); staging proof = dropzone text morphs to `<filename> / Replace`.

**Failed (do not retry):** trusted `Input.dispatchMouseEvent` at elementFromPoint-verified coordinates AND `Input.dispatchKeyEvent` (ArrowDown/Enter on the open typeahead, ctrl+A select-all) — ALL inert this session (probe empty, activeElement stuck BODY, zero captured events); `#98926fbd…` digit-leading UUID id selectors (invalid CSS — `SyntaxError: not a valid selector`; use `[id="…"]`); `js()` helper with raw object returns (comes back `{}` — JSON.stringify inside the page, json.loads in Python); trusting the visible typeahead value alone (kept the typed "St. Petersburg" after a dead Enter with the listbox still open — verify full option string + closed listbox); single-shot evaluate (Ashby re-renders on fills — transient querySelector failures need a ×3 retry with 0.6s sleeps).

**Session-dependence warning:** SentiLink the SAME DAY had trusted `click_at_xy` working on identical Ashby toggles; this session everything trusted was dead. Never assume input routing from a previous fill — run the probe.

## Proven vs failed ledger (Veeva Lever fill, 2026-11-29 — filled clean, skipped at submit)

**Worked:** card-JSON inventory from static HTML, no browser (`lever/01`); name-attr bracketed CSS selectors for every control (`input[name="cards[<uuid>][field0]"][value="Yes"]`); `check`/`select`/`fill`/`upload` agent-browser commands; location input auto-normalizes via Google Places ("St. Petersburg, Florida, United States" → "St. Petersburg, FL, USA", no typeahead interaction); EEO selects by exact option text ("Decline to self-identify", "I am not a veteran"); uploads land (chip renders filename UPPERCASE) though `input.files` reads EMPTY after state handoff — the chip is the proof.

**Failed / gate (do not retry):** Submit with hCaptcha unsolved — the button will not press (Josh confirmed on the real page; 2 hcaptcha iframes + empty `h-captcha-response`). Captcha = user handoff (SKILL §5); an app unsolvable at submit → decision=screened_out per Josh's call (Veeva #137).

**Gotchas:** careers sites fronting Lever (careers.veeva.com) are shells — pull the native `jobs.lever.co/…` apply URL from the page HTML; LinkedIn "Apply on company website" routes `safety/go` → `*.contacthr.com` → final URL; optional marketing-consent checkbox — leave unchecked; no cover-letter slot on this form (resume only).

## Proven vs failed ledger (M&T Bank wd5 R91690 fill, 2026-11-29 — first full agent-browser MCP fill)

**Worked:** agent-browser MCP end-to-end (attach env-CDP to real Helium; click/fill/press/snapshot by ref); trusted-keystroke re-entry recipe for all 9 work rows after the silent drop (`wd5/11`); CLI upload via `AGENT_BROWSER_CDP` + `agent-browser upload` (delete-button count == 1 as the double-fire check); 2-level multiselect by drill-into + exact-option click; date segments via child-segment click + digit press; textContent-eval 24/24 key checklist on the forward Review render (caught the drop AND proved the fix); account creation + activation-link flow with gmail.

**Failed (do not retry):** **MCP `fill` on wd5 as save-persistent input** — synthetic events write the DOM, Save "succeeds" with no banner, and the values are GONE next render (9-row work section dropped to 1); only click+Ctrl+A+type (and date-segment presses) bind. MCP fill on the date spinbutton (partial bind, 2019→2012 corruption); typed-then-cleared multiselect text via `fill('')` (use click + Control+a + Backspace); MCP session binding drifts to the session's own `about:blank#opencode` tab mid-fill (guard: get_url → tab_switch); first Create-Account click no-op (Bitwarden autofill menu covers the button — Escape then re-click); privateemail.com as wd5 account email (graylists Workday verification mail past 20 min / 3 sends — never arrived; gmail delivered in ~7s).

**Gotchas:** wizard was 6 steps here (Autofill / My Information / My Experience / Application Questions / Voluntary Disclosures / Review) — not the 5-step Allstate shape; resume parse seeded 13 work + 4 edu rows with heavy garbage (cert-dump rows, Projects-section bullets dumped into descriptions — match junk by company too); each save keeps ONLY rows touched via trusted input in the current session (parse-provided untouched rows drop too); stray empty URL row → "Errors Found" gate + downstream row-state corruption; question text absent from the AX tree (eval over `formField-*` richText); no cover-letter slot in the whole flow; sticky footer div.css-6zr5c covers bottom controls (scroll 400 + retry ×4 wrapper).
