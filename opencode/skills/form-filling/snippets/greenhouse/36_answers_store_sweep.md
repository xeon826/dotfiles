# GH remix <employer> — answers-store sweep + queue-dispatch repair (<employer> <tracker-row>, this cycle)

**Trigger:** Josh's Submit attempt flagged `question_8708251009` (legally authorized) +
`question_8708250009` (prior position) "This field is required." — both displayed filled
values ("Yes"/"No") on every post-fill sweep. Classic DOM-lying: the sweep verified
control TEXT only.

## Verification doctrine (the gap)
- **NO native `<select>` exists on the GH remix form** (`querySelectorAll('select').length === 0`)
  and `form.checkValidity()` passes VACUOUSLY (react-select inputs carry no native required
  constraints). Any sweep built on `.value`/`checkValidity`/control text can pass while the
  application fails validation.
- The validator reads the **answers store** (useState hook on the form component whose state
  object contains `first_name` + `question_*` keys) plus a companion **errors map** (second
  useState hook whose keys carry "This field is required." strings after a failed submit).
- **MANDATORY post-fill sweep on every GH remix board** (extends greenhouse/20):
  1. Fiber-DFS from any question input up `return` hops (≤80), scanning each node's hook chain
     (`memoizedState.next` ≤30) for the state object containing `first_name` → answers store;
     for objects whose values contain "required" → errors map.
  2. Assert: EVERY required `question_*` key EXISTS in the answers store with a non-empty
     STRING value (option value as string — "0"/"1" for Yes/No, matching whichever sibling
     question bound correctly).
  3. Assert: errors map has NO keys (or none for required questions).
  4. aria-invalid scan is secondary: it can read clean/false at display level while the store
     still fails, and it only flips true after a real Submit attempt.
- Asymmetry trap: a sibling question committing fine from the SAME route (sponsorship bound
  "0" while its two neighbors didn't) makes a control-text sweep look clean. Per-question
  store coverage is the only proof.

## Why the store keys went missing
`inst.selectOption(option)` on the react-select stateNode (greenhouse/35 route) mutated the
internal display state for two of three question components — parent onChange never fired,
store keys never created. Route is board/component-variable; the store never lies.

## Repair recipe (working code shape)
```js
// 1. locate nodes (fresh walk at fix time)
let answersNode = null, errorsNode = null;
let f = el[Object.keys(el).find(k => k.startsWith('__reactFiber$'))];
let hops = 0;
while (f && hops < 80 && !(answersNode && errorsNode)) {
  let hook = f.memoizedState, hi = 0;
  while (hook && hi < 30) {
    const s = hook.memoizedState;
    if (s && typeof s === 'object' && !Array.isArray(s)) {
      const keys = Object.keys(s);
      if (keys.includes('first_name')) answersNode = hook;
      if (keys.includes('question_8708250009') && String(s.question_8708250009||'').includes('required')) errorsNode = hook;
    }
    hook = hook.next; hi++;
  }
  f = f.return; hops++;
}
// 2. dispatch corrected spread — STRING values matching the bound sibling's shape
answersNode.queue.dispatch(prev => Object.assign({}, prev, {question_8708250009: '0', question_8708251009: '1'}));
errorsNode.queue.dispatch(prev => { const c = Object.assign({}, prev); delete c.question_8708250009; delete c.question_8708251009; return c; });
// 3. FLUSH KICK — dispatch alone sits unprocessed in a background tab (React scheduler
//    starvation; the scratchpad window never renders). A discrete event on a store-backed
//    text field flushes synchronously and processes the pending entries with it:
const fn = document.getElementById('first_name');
Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(fn, fn.value);
fn.dispatchEvent(new Event('input', {bubbles: true}));
// 4. settled re-verify in a SEPARATE eval: store keys + errors keys + aria-invalid + control text
```

## Additional findings
- First dispatch attempt WITHOUT the kick did not persist (~13s later store unchanged) —
  always pair dispatch+kick, then settled verify.
- Re-verify store keys after ANY subsequent DOM interaction (20 doctrine): the GDPR uncheck
  click after the fix left q0/q1/q2 + letter intact (confirmed), but the check must run every time.
- GDPR retention checkbox was found CHECKED post-submit-attempt (external hand — applicant or
  sibling cross-write; GH-standard checkbox name renders on multiple boards) — restore decline
  state, re-verify store, flag to the applicant.

## Confirming instance — <employer> <tracker-row> (this cycle 06:08-06:14, all-selects scale)

Same class at full scale: park-time fiber `inst.selectOption` bound only 3/11 selects (state /
consent / veteran — the asymmetry survivors); Submit attempt flagged the other 5 required
question_* keys. Repair 1 = STRING spread on the 5 keys + errors `dispatch(() => ({}))` + flush
kick → store 14→22 keys, settled verify clean.

**NEW failure mode this instance — errors hook RE-FLAGGED after a clean clear** ({gender:
required} re-appeared between +0s and +22s, painted `helper-text helper-text--error` under the
field; a second `dispatch(()=>({})`+kick re-flagged WITHIN 2.5s = live re-writer, not stale
queue). Mechanism: the park-time display-only select left the field's REAL onChange path unfired;
a field-level validator reads the touched/real-path channel, not (only) the answers store.
Bound-sibling asymmetry is the tell (veteran bound at park = real handler fired; gender didn't).
**Fix = fire the REAL hop-16 controlled-node `props.onChange(option)`** (the handler that calls
GH's store callback AND react-select's internal setter) with the exact options object — for
gender (Male "1") AND hispanic (Decline "2", same value as displayed/stored — consolidates the
real-path touch with zero semantic change) — then clear the errors hook + kick. 3s settle CLEAN,
≥1min persistence window held (errors hook absent on fresh walk, painted 0, invalids []).

Field-level read doctrine: hop-3/4 `value:""` on a react-select input is the search-buffer prop —
present on CLEAN fields too; never diagnose from it. The hop-16 select-state node's `value` is
the committed option object. Rule additions: (1) after ANY answers-store dispatch, re-scan the
errors hook on a ≥1min persistence window — a clean immediate read does not prove the fix;
(2) displayed-filled-but-store-absent keys (would transmit blanks) get consistency dispatches
same recipe; (3) errors may live in ONE hook whose keyset CHANGES between reads (5 question keys
→ {} → {gender}) — enumerate by "values contain required", never by expected key list.

## Confirming instance — Stability <tracker-row> (this cycle 06:31-06:47, checkbox-group scale)

Park-time sweep clean WITHOUT any store dispatch — all bindings landed via TRUSTED clicks:

- **Checkbox group store keys carry the literal `[]` suffix** (`question_10319429101[]`).
  Coverage sweeps must match BOTH bare and `[]`-suffixed names — a bracket-less
  `answers.question_X === undefined` check reports ABSENT for a fully-bound group (cost
  several evals here). Group values store as ARRAYS of option-value strings (`arr:4` / `arr:2`);
  the <employer> "non-empty STRING" contract applies to selects/essays, arrays to `[]` groups.
- **Checkbox groups (remix-css native-styled inputs, `[]` ids, no hidden-input mirrors):**
  JS `el.click()` + flush kick + explicit synthetic `props.onChange({target:{value,checked}})`
  all fired the real handler (source-verified: reads `j.target.value`/`j.target.checked`,
  spreads `[...t,v]`) yet the store fragment never appeared — DOM `.checked` binds, store
  doesn't, and React resets `.checked` on re-render (controlled). **TRUSTED MCP clicks on the
  `label[for=…]` bound all boxes first-try** (store arrays + painted checks agree; no
  paint-vs-state split on this board's checkboxes).
- **React-select repair WITHOUT store dispatch:** `inst.selectOption` fired display-only for
  2 of 3 selects (country + authorized) while sponsorship bound "0" from the same route.
  The two `props.onChange` routes that look right are BOTH wrong (input's = search-input
  handler reading `s.currentTarget.value`; the `options`-array node's = react-select internal
  `function(W,X){typeof u=="function"&&u(W,X),R(W)}` — invoking it threw before any state
  change, benign). **Working repair = trusted MCP click on the control → menu mounts →
  trusted click on scoped option id (`react-select-<inputId>-option-N`) → store key
  materializes** ("1"/"0" strings). Human path beats synthetic-event archaeology.
- Answers store lives deep: owner `ml`, hop-21, reachable only via BFS that climbs `return`
  (~25 ancestors) — child/sibling-only BFS from the input finds NO instance at all (the
  StateManager sits at ancestor level). Per-field identity check: `inst.props.inputId`
  must equal the field's id (BFS-with-return can otherwise grab a neighbor's instance).
- Store also carries `cover_letter`, `cover_letter_text`, `resume`, `resume_text` keys —
  letter paste + resume upload are store-bound (stronger than chip-only proof).
- Dial-code `country` select: display/ITI-bound (`+1`, `.iti__selected-country`), NO store
  key — widget-derived, not `question_*`; coverage gate unaffected. Phone binds as E.164
  string (`<phone-e164>`); location binds as plain string + `latitude`/`longitude`/
  `country_short_name` geocode keys.
