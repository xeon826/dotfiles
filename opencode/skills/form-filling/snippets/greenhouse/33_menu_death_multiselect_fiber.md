# greenhouse/33 — <employer> board: menu-mount death, multi-select fiber commit, coupling ×5

Board: `job-boards.greenhouse.io/embed/job_app?token=<jid>&for=<employer>` (standalone embed, classic form, remix-css selects). Row 867 <employer> Pro Architect SE-US — parked at review this cycle, fills-Helium, agent-browser MCP.

## 1. Menu-mount death mid-form (NEW failure mode)

Symptom: react-select control clicks STOP mounting menus partway through a long form. Probe: input `connected:true`, `focused:true`, fiber `menuIsOpen:false`, **zero `[class*="menu"]` nodes in the DOM** (not hidden — absent). Typing into the input sets the DOM value but react-select's onChange never propagates (buffer shows in DOM, no menu, no filter).

Working recovery ladder (proven ×3 fields):
1. `type('[id="<fieldId>"]', '')` (clear buffer — harmless even if it doesn't bind)
2. trusted MCP `press({selector:'[id="<fieldId>"]', key:'ArrowDown'})` — **ArrowDown mounts the menu** (react-select keyboard-open path bypasses the dead mousedown path); the filter may or may not apply (inconsistent) — expect ALL options or the filtered subset
3. read visible options (offsetParent filter), find target by exact id `react-select-<fieldId>-option-<idx>` AND verify its text
4. trusted click the option id → singleValue readback verify

Do NOT blind-Enter after ArrowDown: with an unapplied filter the first option is highlighted and Enter commits the WRONG value.

## 2. Zombie-menu toggle trap (cost two dead commits)

Clicking a control whose menu is ALREADY OPEN toggles it CLOSED — the subsequent "no options visible" read is your own toggle race, not a dead menu. Before any control click, check open-menu state; before diagnosing "menu won't mount", confirm you didn't just close it.

## 3. Stale-coordinate mis-click guard (long pages)

A trusted control click on a ~5000px form can land on an UNRELATED field's control (opened a Yes/No menu from a field thousands of px away; the intended field stayed untouched — committed values were intact). Guard: after readOpts, verify the visible options' ids carry the TARGET field's prefix (`react-select-<id>-option-`); if they belong to another field, a mis-click opened that field's menu — blur/Escape it and re-approach. Also: a control click that opens a menu on an already-COMMITTED single-select just overlays options — it does not clear the value (verify, don't panic).

## 4. Multi-select ("mark all that apply") NEVER binds via trusted option clicks (NEW)

The proven option-id click ladder commits single-selects fine but MULTI-select fields stay EMPTY (ok:true on the click, no chip, control still "Select..."). Working commit — fiber onChange with the ARRAY form:

```js
// walk fiber from input; find node whose memoizedProps has: onChange fn + options array + ('value' in p) && p.value === null
// (that's the controlled select-state node — value null = unselected; isMulti true)
target.onChange([opt]);   // opt = options[idx] ({label, value:"<posting-id>", ...} — values already STRINGS)
```

- The lvl-16 handler shape is `function(W,X){typeof u=="function"&&u(W,X),R(W)}` — calls GH's store callback AND react-select's internal setter: display + store in one call.
- Do NOT grab the lvl-3/4 handler (`s => { ... s.currentTarget.value ... }`) — that's react-select's input-change handler; calling it with an option throws `Cannot read properties of undefined (reading 'value')`.
- **Verify chips in a SEPARATE eval** — same-eval readback reads PRE-FLUSH state (EMPTY) and misleads; post-flush chip + fiber value `[{label:"Man", value:"<posting-id>"}]` are the proof.

## 5. Digit-leading field ids

Demographic question ids arrive digit-leading (`<posting-id>`) — `#<posting-id>` is INVALID CSS everywhere (click/type/press selectors): always `[id="<posting-id>"]` attribute form.

## 6. EEO coupling loop — 5th board confirmation (<employer>)

After committing the EEO trio, gender display CLEARED and hispanic echoed "Decline To Self Identify" (overwriting a committed No); race NOT in DOM at that point. Restore ladder: re-commit gender → hispanic=No → race MOUNTS (id `race`). Stable end-state: gender=Male + hisp=No + race mounted-blank (banked combo: race blank + Hispanic No per EEO-blank rule; flag at park). Veteran Status commit was unaffected.

## 7. Board deltas

- State-of-residence = 50 CHECKBOXES (`question_...[]` native inputs — `input.click()` binds, `.checked` readback is proof), not a typeahead.
- Cover letter: Attach/Dropbox/**Enter manually** (`button[data-testid="cover_letter-text"]` → async `#cover_letter_text`) — b64 setter + input/change events; 1578/1578 exact-length + head/tail/dash-count verify.
- Resume upload: MCP `upload({selector:'#resume', files:[...]})` → `uploaded:1` + filename chip = staging proof. Post-morph `document.getElementById('resume')` returns NULL (input REMOVED, not hidden) — `input.files` reads are impossible; chip is the only proof (extends 24/31).
- Sections: contact → resume/CL → LinkedIn(required) + US-living + 50 states + worked/interviewed + work-auth + sponsorship → 4-question architecture battery (ownership/distributed/AI/years bands) → "U.S. Standard Demographic Questions" (all voluntary) → VEVRAA/Voluntary Self-Identification trio. **NO comp, NO how-heard, NO essays** — comp anchor and source have no landing spot (866 precedent ×2); note in fill list.
- reCAPTCHA: badge-only, no widget div.
- No server draft → park keeps the tab alive; Submit + Apply both enabled-unclicked at park.

## Rewalk deltas (this cycle, restart-recovery; walk 3 = 02:37 ET)

- Walk 2 reached 20/28 fields (all 12 single-selects + Florida + country + letter) before the
  fills-Helium instance died silently (~02:28 ET — no OOM/crashpad trace; killed every fills tab
  incl. other lanes' parks). Walk 3 full re-fill from the staged pair; recipes identical, zero
  mis-commits (filter-first country applied proactively — see 32's id-shift race).
- **EEO coupling loop is NOT deterministic:** walk 2 fired (gender cleared + hispanic echoed
  Decline, ×5-precedent behavior); walk 3 committed the trio straight to the stable end-state
  (Male / No / not-protected + race mounted-blank) with no echo. Don't pre-assume the fire; keep
  the coupling-watch read after the trio commits.
- **Multi-select fiber `onChange([opt])` re-proven first-try ×2** (Man; "I don't wish to answer") —
  lvl-16 state node, options read from the fiber, chip verify post-flush. The fiber value re-read
  in a post-commit walk can grab the wrong node (reads the search buffer "") — the multiValue chip
  is the registration proof.
- Years band option text carries an en-dash: "8–10 years" (match by contains-8-and-10, not by the
  ASCII hyphen form).
