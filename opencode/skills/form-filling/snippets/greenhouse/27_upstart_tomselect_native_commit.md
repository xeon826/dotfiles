# <employer> GH board — Tom Select native-commit recipe (<tracker-row>, this cycle)

Careers.<employer>.com hosts the GH apply form INLINE on the posting page (custom <employer>
GH form, Tom Select widgets, dark theme). Entry: careers root → EXPLORE OPEN ROLES →
search box ("Core Pricing") → posting card → inline form. No separate Review step —
the APPLY button (type=submit) goes straight to submission; park before it.

## Widget facts

- Form selects are Tom Selects (`*-ts-control` ids) wrapping NATIVE `<select>` elements
  named `form_submission[fields_attributes][N][job_questions][<hash>]`.
- The a11y snapshot exposes option children with refs EVEN WHILE CLOSED (options
  pre-render in DOM, display:none). Trusted clicks on those refs fail
  `DOM.getBoxModel: Could not compute box model` — and one such "failed" click
  landed anyway (blur-commit of the highlighted option). Unreliable either way.
- Open→pick across execute-call boundaries fails: dropdown closes between calls
  (GH form re-render on blur). Same-call open→snapshot→click also errored 7/7.

## WORKING recipe: native select + prototype setter + events

```js
const sel = [...document.querySelectorAll('select')]
  .find(s => s.name.includes('job_questions') && [...s.options].some(o => o.text === 'Male'));
const opt = [...sel.options].find(o => o.text === 'Male');
const setter = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value').set;
setter.call(sel, opt.value);
sel.dispatchEvent(new Event('input',  {bubbles:true}));
sel.dispatchEvent(new Event('change', {bubbles:true}));
```

- Commits native value AND syncs the visible control (verified by screenshot —
  filled selects render the committed label in muted style).
- Verify via native-select dump: name → selectedOptions[0].text. Do NOT trust
  tsDisplay probes (`closest('.ts-wrapper')` returned null here).
- Location field = `fields_attributes[3][locations_json][]` (value is a JSON blob
  {"city","state","country_code"}); a REQUIRED twin job_question (25c67cfd…,
  options exactly ""/United States/Canada) sits in the same block — fill BOTH.
- Phone auto-formats to <phone-e164> style once the (default US +1) country applies.

## Traps

- **Option-text collision:** locating a select by "the one whose options include
  'No'" matches the FIRST such question — two No-questions (sponsorship,
  previously-employed) collided and one stayed EMPTY. Locate by name-hash or by
  label-block climb instead, then pick the option within THAT select.
- **Stale-ref misfire after text-fill re-renders:** a ref valid pre-fill resolved
  to a different widget post-fill (opened the page-chrome Categories browse filter).
  Re-snapshot and re-map by label text after any fill batch.
- **Page chrome vs form:** the careers page carries Categories/Locations browse
  filters (form_categories_N-ts-control) — NOT application fields. A stray pick
  there ("Engineering Department") is cosmetic; ignore, note in report.
- Upload: `input[type=file]` #question_4_0_4_0_0 (visible), accepts PDF/doc/img/zip;
  MCP upload staged byte-exact; proof = Choose-File row showing the filename.
- This board: NO cover-letter slot, NO comp/degree/years fields, NO essays, NO
 captcha. EEO = veteran + race + gender selects (native-commit recipe works).
