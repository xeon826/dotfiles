# Ashby <employer> variant — hooks typeahead commit, radio paint-vs-state split (this cycle, <employer> <tracker-row> parked at review)

Surface: agent-browser MCP on fills-Helium (mcp-fills wrapper, port 9223, `--input-mode human`).
Entry: Glassdoor `job-listing/j?jl=<id>` Easy Apply click mounted NOTHING (no dialog, no tab —
GD third-party apply needs its own login wall we didn't fight). Pivot: resolve the ATS directly —
Greenhouse boards-api 404 for `<co>` → Ashby board `jobs.ashbyhq.com/<co>` 200.
`postingDescriptionJobBoardSummary` API 401s unauthenticated — scrape the BOARD PAGE HTML instead:
title and UUID both server-rendered; pair them via
`re.findall(r'"id":"([a-f0-9-]{36})"[^{}]{0,200}?"(?:title|name)":"([^"]*<Title fragment>[^"]*)"', html)`
→ `https://jobs.ashbyhq.com/<co>/<uuid>/application` direct nav. Light form confirmed by inventory
before any fill: resume upload + name/email + phone/LinkedIn + how-heard checkbox grid (18) + 2
conditional follow-ups + work-auth radio (3) + location typeahead + comp number + EEO gender(3)/
race(8, includes Hispanic as option — no separate question)/veteran(3) + visible reCAPTCHA
Enterprise anchor (256×60 iframe) + Submit. NO CL slot, NO essays, NO skills typeahead, NO
years/degree fields. No server draft → park keeps browser alive.

## 1. Typeahead: Enter dead AND trusted option-click dead → fiber onClick with FULL event

Location typeahead (placeholder "Start typing...", no name/id). The `/01` recipe got as far as it
ever does — setter-type FULL string, listbox mounts, first option exact-match aria-selected=true
(PA decoy at option 2, unhighlighted) — then BOTH commit paths failed:

- MCP `press Enter` on the input: input.value = full string BUT hooks state showed
  `{inputText, open:true, highlightedIndex:0}` — menu still mounted, no selected-item state = dead.
- Trusted MCP click on the option `[id=":r3:"]` (rect on-screen after auto-scroll): menu still
  open, 6 options still visible = also dead.

This variant's combobox is HOOKS-based (downshift-style) — the RE-WALK4 `selectOption` instance
walk finds NOTHING (`stateNode.selectOption` never defined anywhere up the fiber). The commit that
worked: the option element's `__reactProps$.onClick` — but the bare synthetic event
`{preventDefault(){}, stopPropagation(){}}` (<employer>/<employer> recipe) THROWS
`"Cannot read properties of undefined (reading 'focus')"` — the handler reads `event.currentTarget`.
Full event shape that committed:

```js
const evt = {preventDefault(){}, stopPropagation(){}, persist(){},
             currentTarget: opt, target: opt, type: 'click',
             nativeEvent: new MouseEvent('click', {bubbles: true})};
p.onClick(evt);
```

Commit proof (same doctrine): listbox UNMOUNTED + full option string in input. One call gap
before the verify eval (flush lag).

## 2. Radios: JS click binds the ANSWER MODEL — but the DOT MAY NOT PAINT

`input.click()` on radios returned checked:true — but the viewport screenshots showed hollow
circles for the CHECKED option. Pixel analysis (crop the saved screenshot with PIL, histogram per
circle) proved checked vs unchecked circles BYTE-IDENTICAL (zero accent pixels), while the
Glassdoor CHECKBOX — clicked the same JS way on the same form — painted its checkmark brightly.
So checked-state CSS works on this form; the RADIO dot specifically does not render its fill.

The binding is nonetheless real, proven at four independent layers (fiber walk from the input):

- question component (`Znt`, props carry `fieldEntryId` + `field{path,title}`) hook state i=0 =
  the selected option VALUE STRING;
- hook state i=1 = mutation result `{called:true, loading:false, data:{setFormValue…}}` — the
  value was PERSISTED through Ashby's GraphQL form layer;
- radio-group component (`bQe`) props `value` = the same selected string;
- DOM: `input.checked` + container `data-checked=""` attr + `_checked_` classes on container AND
  label + option div className carries literal `"true"`.

**Doctrine delta: on Ashby radios, a hollow-looking dot in a screenshot is NOT evidence of an
unbound answer.** Verify binding via the fiber/state layer (or input.checked + data-checked
presence), and flag the paint quirk to Josh at handoff so he doesn't misread the form as
half-filled. (Checkbox visual paint stays a valid verdict surface — it works.)

Structure note: radio inputs are `opacity:0` with a custom `<span class="_container_"><span
class="_circle_">` visual — the visible circle is NOT the native input; `.checked` readback and
the paint can genuinely diverge. Labels associate via `label[for]` (no wrapping label) — match
options by label text through `label[for]`, click the input directly.

## 3. Checkbox grid: match by name attribute

How-heard grid checkboxes have NO wrapping label (`closest('label')` = null; association is
`label[for]`). Match by `input[type=checkbox][name="Glassdoor"]` — a `closest('label')`-text
finder silently finds NOTHING (this lane's first checkbox probe failed exactly this way).

## 4. Upload + autofill banner

"Autofill from resume" banner present with Upload-File button, but the parse did NOT prefill or
overwrite anything on this board (name/email/phone all empty after upload; no post-upload wipe
either — the <employer> overwrite hazard did not reproduce). `_systemfield_resume.files.length` read 1
after upload (unlike <employer>'s permanent 0); chip + Replace button = staging proof either way.

## 5. Screenshot CDP transient timeout

`Page.captureScreenshot` can time out while the instance is perfectly healthy (hit once mid-lane).
Recovery: liveness re-check (no `~/.agent-browser/browsers/` chrome procs, `:9223/json/version`
answers, tab eval returns origin) then retry — second attempt succeeded.

## Park state

Filled + verified end-to-end, Submit NOT clicked (visible reCAPTCHA Enterprise + lane
autosubmit-off). Screenshots: `park-review-fullpage.png`, `park-review-workauth2.png`,
`park-review-final.png` in the lane staging dir.
