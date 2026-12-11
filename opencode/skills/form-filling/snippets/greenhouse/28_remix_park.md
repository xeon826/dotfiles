# Greenhouse remix-css on agent-browser fills-Helium — <employer> park (<tracker-row>, this cycle)

End-to-end parked at review. Direct job-boards.greenhouse.io entry (form renders INLINE on the
posting page — no iframe barrier, a11y snapshot reaches every field; no standalone-URL hunt needed).
Posting liveness pre-check: `GET https://boards-api.greenhouse.io/v1/boards/<board>/jobs/<jid>`
(free, no credits) — check `live: !body.error` + `updated_at` before any fill work.

## Board shape (<employer>, remix-css UI)

- NO salary/comp, NO years-of-experience, NO degree-equivalency, NO essays, NO start-availability.
- Education section optional: School/Degree/Discipline/year spinbuttons — school typeahead catalog
  lacks non-university schools (East Central College absent, this cycle finding re-confirmed) →
  leave education entirely blank, resume carries it.
- "Do you know anyone who works at <Co>?" is a REQUIRED textarea (id question_*) — answer "No".
- Cover letter = file input `#cover_letter` + "Enter manually" pill button IN THE SAME SECTION;
  clicking it mounts `<textarea id="cover_letter_text">` (file input stays in DOM, harmless empty).
- EEOC section (required): 4 comboboxes with NUMERIC ids (326/327/328/329 = gender/transgender/
  race/veteran). Digit-leading → select via `[id="326"]`, never `#<tracker-row>`.
- Voluntary Self-ID section (optional): `#gender` `#hispanic_ethnicity` `#veteran_status`.
- Required consent checkbox `#gdpr_demographic_data_consent_given_1` (GDPR demographic consent —
  agent-checkable, data-privacy consent class).
- Visible reCAPTCHA (g-recaptcha-response textarea present) → Submit belongs to the user.
- Question combobox ids: question_71253964 (privacy notice, single "I acknowledge…" option),
  66 (how-heard), 67 (LinkedIn, plain text), 68 (AI familiarity 1–5 scale), 69 (work auth),
  70 (sponsorship). Map ids → labels by walking `label` elements with htmlFor BEFORE filling.

## Working recipes

- **Text fields**: MCP `type({selector:'#id', text, clear:true})` — binds first try (Ember-classic
  inputs). Phone auto-formats to "<phone-formatted>" — readback shows formatted value, not an error.
- **Flyout comboboxes**: trusted click on the input → `react-select-<field>-listbox` opens →
  options carry `react-select-<field>-option-N` ids → click exact match. No Escape needed between
  fields here (menu closes on option commit; verified openMenus:[] after each pick).
- **Location typeahead**: click `#candidate-location` → type filter → async settle ~1.5s → decoy
  disambiguation required ("<home-city-state-country>" vs "…, Pennsylvania, …" —
  pick by FULL option text, ids are non-sequential (option-1 FL, option-3 PA)).
- **Cover letter verbatim paste** (byte-exact, dash-safe): shell `sed -n` the letter lines →
  check ASCII-only/LF-only/dash-count → `base64 -w0` → in-page `atob(b64)` → strip trailing file
  newline → `HTMLTextAreaElement.prototype.value` setter + input+change events. Verify: exact
  length, dash-line count, no literal `\n`, first/last anchors. (b64 recipe from gd-smartapply/04,
  re-proven on GH classic/Ember.)
- **Resume upload**: MCP `upload({selector:'#resume', files:[<path>]})` → input MORPHS AWAY from
  DOM + filename chip appears ("Resume/CV*<filename>" section text) = staging proof. Verify staged
  file identity LOCALLY when the form has no parsed preview: unzip docx word/document.xml, grep
  the title signature + present employer (this board has NO resume-parse section — parsed-content
  gate reduces to chip + local identity check).

## Verification traps

- **EEOC section renders multiValue CHIPS, not singleValue** — a full-page `[class*="singleValue"]`
  scan misses all 4 EEOC fields (they're single-pick but render as chips with fiber value arrays
  `[{label,value,freeform}]`). Scope per-field: climb from `input#<id>` to the react-select
  container, read multiValue textContent + fiber `props.value`. Don't conclude "unfilled" from a
  singleValue-only scan.
- Final full-page screenshot catches everything the DOM scans summarize (sticky-header artifact
  caveat doesn't apply — no sticky header on this board).
- Park state: Submit enabled, zero visible errors, zero `data-agent-halt` markers (none installed
  — single-lane fill), consent checked. Browser stays ALIVE after park (GH keeps no server-side
  draft for anonymous applies — closing kills Josh's Submit).

## Re-run after idle-tab-loss (this cycle, <tracker-row> second pass)

The parked tab died during ~1.5h idle while the fills Helium browser stayed alive (`/json/list`
showed only about:blank) — with no server-side draft the ENTIRE fill was lost and had to be
re-run from scratch. Recovery recipe (proven end-to-end):

1. **Dead binding**: MCP `open` on the dead session fails `tab_gone: bound tab is gone (target
   …, last url <sibling lane's URL>)` — the baked target id survives but its tab doesn't. Fix:
   `agent_browser_tab_new({url})` re-binds fresh; verify `location.href` + `#opencode` marker.
   The browser itself needs NO relaunch/reload — only the tab and binding are gone.
2. **Re-verify staged artifacts every run**: the canonical resume file had been re-staged between
   passes (15,841 → 15,840 B, CDKTN→CDKTF fix) — never assume the byte size/content from a prior
   session; re-run the local identity check (unzip docx → title-sig + employer grep) and the
   letter b64 regen (2131 B / 6 dashes / b64 len) before upload/paste.
3. **Same-run option ids are stable across identical renders** (country option-0, LinkedIn
   option-10, AI-4 option-3, race decline option-9, veteran option-1, voluntary decline option-2
   identical both passes) — but re-enumerate and exact-text-match before each pick anyway.
4. **Guard-check consistency**: a defensive abort written against an enumeration payload key the
   script doesn't return (dropped `open` key) aborts on GOOD data — the flyout stays open, so
   re-verify state and click directly; don't blind-restart the sequence. Align guards with the
   actual payload keys.
5. Full re-fill cost with the recipes: ~8 min. Every committed value re-verified via chips/fiber,
   letter byte-exact (2130/6/22), final sweep 0 errors, Submit enabled-untouched, reCAPTCHA
   visible → park again.

## Menu-independent selectOption route (this cycle RE-WALK4, contested lane — extends §2)

When a sibling fill lane shares the browser, focus-steals kill react-select menu dwell (mounted
menus close in cross-call gaps; MCP-type mounts are ~50%). Commit WITHOUT any menu: from the
field input walk `__reactFiber$` `.return` hops to the fiber whose `stateNode.selectOption` is a
function; collect options from `selF.memoizedProps.options` / `sel.props.options` (static
selects) or the instance's `state.focusableOptions` (async — cached after any prior mount);
call `sel.selectOption(optionObject)`. Same-tick `.select__single-value` reads EMPTY (flush
lag) — proof = settle re-read of singleValue + fiber `state.selectValue`. 7/7 first-try across
<tracker-row> (location + 6 selects). In-eval mount-poll (async IIFE, ~250ms ticks) closes the
cross-call gap for trusted-type mounts but still lost to steals — the instance route is the
contested-lane default. Synthetic setter+input events do NOT trigger react-select async loads.
