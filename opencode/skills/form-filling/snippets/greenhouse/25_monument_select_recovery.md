# greenhouse/25 — <employer> board: remix-select commit failure + type-to-filter recovery (agent-browser MCP, fills Helium)

Row 338, this cycle. Board `<employer-board-slug>`, job <posting-id>. Proven end-to-end, parked at Review.

## Symptom
Identical trusted recipe (click select → wait → click `react-select-question_N-option-M` → Escape) committed
5/7 selects but failed ×2 on ONE select (SQL skills): click reported ok, menu closed, NO `[class*="singleValue"]`
committed. Fresh re-enumerate + immediate re-click also failed. The 5 others bound first try — failure is
per-widget, not recipe-wide.

## Recovery that worked (first try)
Type-to-filter collapse + Enter (Ashby keyboard-commit recipe, proven on GH remix):
1. Escape to close any menu.
2. Click the select input (opens menu fresh).
3. `type({selector:'[id="question_N"]', text:"<filter>", clear:true})` — trusted keystrokes drive react-select's filter.
4. Verify the menu collapsed to EXACTLY ONE visible option (`offsetParent !== null` filter) — filter text must be
   unique to the wanted option ("Advanced" matched only "4. Advanced -…" here; "Expert" tier text did not contain it).
5. `press({selector:'[id="question_N"]', key:"Enter"})` — commits the single (auto-highlighted) option.
6. Escape + verify the option's text appears in the `[class*="singleValue"]` array.

Caution (Ashby trap): typing auto-highlights the first option; Enter commits the HIGHLIGHTED one. Only Enter when
the filtered list has exactly one option, or after verifying which is highlighted.

## Board notes (<employer> "enumerate per board" doctrine reconfirmed)
- Question set: years-band select ("0-1+ / 2-3 / 4-5 / 6+ years of experience" — no finer top band, 10 yrs answers
  "6+"), JS knowledge on a 1–10 comic scale ("7 - expert, I would be an asset…", "10 - best-of-the-best, top 1%"),
  React/Angular/Vue + Typescript/Java/Python same 1–10 scale, SQL on 1–5 descriptive tiers (Novice/Beginner/
  Intermediate/Advanced/Expert with full-sentence descriptions), "Expected Compensation" optional free text with
  "in USD" hint. NO EEO section, NO cover-letter slot, NO location typeahead (country select + city/state free text).
- Contact block: phone = ITI tel input; MCP `fill` commits raw digits (ITI renders as typed), ITI country defaults
  United States. Country contact field = react-select of 488 DIAL-CODE options ("United States +1", option id
  `react-select-country-option-0`, renders "+1" as singleValue).
- ITI noise: `iti-0__item-*` phone-country listboxes sit in the DOM and match `[role=option]` scans even closed —
  scope option queries by `react-select-question_N-option-` id prefix and filter `offsetParent !== null`.
- Resume upload: MCP `upload({selector:"#resume"})` on the hidden input; post-upload the input MORPHS (id lookups
  return null, `input.files` unreadable) — filename chip in the Resume/CV* section is the staging proof.
- Glassdoor entry path: listing "Apply on employer site" (`[data-test=applyButton]`, onclick button) → interstitial
  modal "You're all set to apply" → `[data-test="skip-info-gathering"]` ("Skip for now") dismisses → link-out opens
  a NEW tab (poll `tab list`, re-bind, in-eval `location.href` verify). The GD listing tab itself navigates to a
  search page as a side effect — expected, the flow lives in the new tab.
