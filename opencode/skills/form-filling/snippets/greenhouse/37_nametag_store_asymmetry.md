# greenhouse/37 — <employer-board-slug> board: h16 first-fire store miss + per-module hook keysets

Row 876 Full Stack Engineer Product Platform — GH board `<employer-board-slug>`, jid **<posting-id>**
(boards-api live ×2), this cycle, fills-Helium, parked at review. Standalone embed,
remix-css classic inline, light board.

## Board shape
- Fields: first/last/preferred/email, `#country` (244 dial codes), ITI phone,
  `#resume`/`#cover_letter` file groups + Enter-manually, `question_7714052009` LinkedIn
  (optional), `question_7714053009` work-auth* (Yes value "1"), `question_7714054009`
  sponsorship* (No value "<posting-id>" — GH id-style, not 0/1; never assume Yes/No values).
- **NO comp, NO how-heard, NO essays, NO EEO, NO captcha (badge OR widget), NO GDPR
  checkboxes** (boards-api data_compliance consents all false). Salary anchor has no
  landing spot (866/867/36 ×4).
- Country commit drove the ITI dial code through the coupled h21 handler
  (`setCountry(k.value.toString())`) — ITI flipped to "+1" without touching the phone.

## h16 route + first-fire store miss (extends 36 <employer>)
- Hop map matched <employer> exactly: h0/h3 event-style (`s.currentTarget.value` —
  THROWS "reading 'value' of undefined" when passed an option object; do NOT diagnose
  from the throw, it is the wrong hop), **h16 controlled node (`stateNode.selectOption`
  + `onChange(W,X){u(W,X),R(W)}`)** fans to both the store writer (h21 `bt(name,B)`)
  and react-select display.
- `props.onChange(option)` at h16 committed 3/3 displays first-try; **but q3009's store
  key was ABSENT in the sweep seconds later while its two siblings landed** — the exact
  <employer> asymmetry, on the SAME route that worked for the siblings. A single h16 fire
  can miss the store key. **Fix: re-fire h16 once + 500ms settle → key present, dispatch
  repair not needed.** Cheap insurance: always re-fire once on a not-in-store question
  before reaching for the queue dispatch.

## Per-module hook keysets (walk-anchor trap)
- The answers state is NOT one hook: a `first_name`-anchored walk found a hook with
  `cover_letter`/`cover_letter_text` keys; a question-anchored walk found one with the
  `question_*` keys — **neither object carries both keysets**. A store detector that
  requires `'first_name' in s && 'cover_letter_text' in s` reads NOT_FOUND while the
  form is fully committed.
- Sweep doctrine: walk from the REQUIRED QUESTION input with disambiguator
  `'first_name' in s`; verify optional-field state (letter) in the DOM — a CONTROLLED
  textarea holding the exact bytes across re-renders is bound state (this lane: 1855ch
  held through 4 re-render churns + the letter was seen in store at sweep 1).

## Tab war (guard proven again)
- Bound pointer drifted to the sibling's tab (Stability, `for=stabilityai`) between
  inventory and first write batch — **GUARD-FAIL, zero writes** (36 doctrine works).
- Working pattern: `tab_switch` + guarded write eval in ONE execute call (switch+act in
  a single Code Mode program shrinks the cross-call window to ms); re-locate the tab by
  URL in `tab list` (tN labels churn), never trust a cached label.

## Park
All required q_* non-empty STRINGs, errors map clean ×3 scans, persistence ≥2min,
aria-invalid 0, 0 open menus, emptyVisibleInputs [], Submit enabled/pe:auto/no-halt,
no halt markers. Park screenshot eyeballed (correct subject — screenshot follows the
daemon ACTIVE tab: tab_switch immediately before the call).
