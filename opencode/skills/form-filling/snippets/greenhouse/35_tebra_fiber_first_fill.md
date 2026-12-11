# Greenhouse <employer> board — fiber-first fill, coupling ×6 re-proven (<tracker-row>, parked at review this cycle)

Surface: agent-browser MCP on fills-Helium (9223), inline form on job-boards.greenhouse.io/<employer>/jobs/<gh_jid> (classic embed, no iframe barrier). gh_jid resolved via boards-api `/v1/boards/<employer>/jobs` (free, confirms liveness).

## 1. Dispatch-fire commit is board-variable — fiber selectOption is the reliable closer

<employer>/34's full mouse-sequence dispatch (mousedown→mouseup→click) opened menus and found
options here, but commits came back UNBOUND (country) or late-bound (location only showed on the
settle re-read — same-tick reads lie). The working route for ALL selects on this board:

```js
const findInst = el => {
  const fk = Object.keys(el).find(k => k.startsWith('__reactFiber$'));
  if (!fk) return null;
  let f = el[fk];
  for (let i = 0; i < 40 && f; i++) {
    const sn = f.stateNode;
    if (sn && typeof sn.selectOption === 'function') return sn;
    f = f.return;
  }
  return null;
};
const inst = findInst(document.getElementById(id));   // e.g. 'country'
const opts = (inst.props && inst.props.options) || (inst.state && inst.state.focusableOptions) || [];
inst.selectOption(opts.find(o => (o.label || '').toString() === want));
```

- Works for SINGLE **and** `props.isMulti` selects (react-select appends for isMulti) — <employer>'s
  separate fiber-onChange([opt]) handler route was NOT needed. 15/15 first-try (country dial codes,
  location typeahead cached options, 3-option address country, 50-state list, Yes/No ×2, EEO trio,
  6 survey selects).
- Location async options WERE in `state.focusableOptions` after one setter-type ("<home-city>")
  fired the load — menu never needed.
- Proof = settle re-read of `inst.state.selectValue` (fiber) + control-scoped
  `[class*="singleValue"],[class*="multiValue"]` (dom). Same-tick reads lie; re-read after ~400-500ms.
- Required-but-empty scans on react-select inputs ALWAYS report empty (`input.value` is the search
  buffer, not the value) — never a failure signal; check chips/fiber instead.

## 2. Race late-mount + coupling loop ×6

Park sweep caught `race :: Please identify your race` mounted EMPTY after gender=Male + hispanic=No
commits (absent from the pre-fill inventory). race="Decline To Self Identify" commit → race
UNMOUNTED + hispanic display echoed "Decline To Self Identify" (overwrote the committed No).
Restoring hispanic=No → race remounted empty. Banked combo (Hispanic=No + Race=Decline) impossible
again — stable end-state = Hispanic=No + race blank + flag "pick Decline To Self Identify if Submit
rejects". Re-scan for late-mounted selects right before park; the id-scoped sweep doesn't know about them.

## 3. Board shape (<employer>)

- Contact: first/last/preferred/email, `#country` (244 dial codes → "United States +1" renders "+1"),
  ITI phone (raw digits → "<phone-formatted>"; post-init verify `.iti__selected-country` aria-label),
  `#candidate-location` typeahead with FL/PA St. Petersburg decoy (exact full-text
  "<home-city-state-country>").
- Address block: legal first/middle/last, country = 3 options (United States/Costa Rica/Outside),
  addr line 1/2, city, 50-state select, postal. LinkedIn + Website optional text.
- Work-auth Yes/No + sponsorship Yes/No (plain option labels).
- Demographic survey: gender-identity/race/orientation = multi ("mark all that apply"), transgender/
  disability/veteran = single; all carry "I don't wish to answer".
- Voluntary Self-ID: gender (Male/Female/Decline), hispanic (Yes/No/Decline), veteran_status
  ("I am not a protected veteran" / identify / don't-wish).
- resume + cover_letter file groups with Attach/Dropbox/Drive/"Enter manually"; "Enter manually"
  mounts `#cover_letter_text` (b64 setter + input/change, length+anchor verify — 2153/2153 here).
  Resume upload morphs the input away; filename chip + "Remove file" = staging proof.
- reCAPTCHA badge only (`g-recaptcha-response` textarea len 0). "Autofill my application" present, untouched.
- NO comp/years/essays/how-heard/start/relocate fields. No server-side draft → park keeps the tab alive.

## 4. Park hygiene

Scoped visible-option sweep must read 0 (was 0 here — fiber commits never leave menus open).
Full-page screenshot corroborates; fiber+DOM double-read is ground truth.

## 5. Re-fill refinements (this cycle re-fill, same gh_jid — recipe re-proven 15/15 first-try)

- **Location options land in `props.options`, NOT `state.focusableOptions`** on re-fill: setter-type
  ("<home-city>") triggered the parent fetch, options arrived in `inst.props.options` (parent-fed
  sync select) while `state.focusableOptions` stayed empty the whole time. Check BOTH when polling;
  ~2-4s after the input event. Exact-match commit vs 6-option set incl. PA + Russia + Colorado decoys
  worked unchanged. `menuIsOpen` never in state; menu never opened — parent fetch is input-driven.
- **Race coupling did NOT re-fire**: race (<posting-id>) stayed blank and hispanic display stayed "No"
  through the whole fill + park sweep — the ×6 loop of the first fill is a first-fill-only hazard;
  keep the leave-blank end-state, still re-scan before park.
- **Park sweep false positive**: ITI's `iti__country-list` (244 country options) permanently sits in
  DOM matching `[role="listbox"]`-family sweeps, display:block + visibility:visible but **0×0 rect**
  (closed dropdown fixture of the phone widget). Exclude `.iti__country-list` or require nonzero
  rect — "must read 0" means VISIBLE option menus.
- **Typed-MCP eval envelope gotcha**: `agent_browser_eval` page result nests at
  `response.data.result` — a naive `res !== 'MARKED'` string check on the raw return object is
  always true and early-returns past the follow-up call (cost one skipped click; click itself was
  fine on retry). Unwrap or `JSON.stringify(res).includes(...)`.
- `Enter manually` pill: `button.btn--pill` (text match) + temp attribute selector for the MCP
  trusted click; textarea mounts empty; b64→atob→setter + input/change verified exact-equal
  (`value === atob(b64)`, 2153/2153, 9 paragraphs, anchors Hello,/Kind regards,/phone end).
- Resume upload via MCP upload tool on `#resume`: input morphs away, staging proof = filename chip
  + icon-only `button[aria-label="Remove file"]` (no text content — text-based button scans miss it).
