# Greenhouse NEW UI (remix-css): react-select commit via React fiber — no menu needed.
# Proven 2026-11-29 Coinbase fill. Every select on the new GH form is react-select
# (select__input, aria-expanded, react-select-<field>-* live regions). Open-and-pick
# FAILS: clicks/types only focus the control, synthetic mousedown/ArrowDown bounce
# (isTrusted-gated). Commit directly through the fiber instead.
#
# !! INCOMPLETE ALONE (learned 2026-11-29 same fill): the fiber props.onChange
# commit updates ONLY the react-select display state. GH's authoritative answers
# store (useState on the form component, string-valued per the Field normalizer
# contract) never receives the value -> Submit fails with "This field is required."
# on every question select while the controls LOOK filled. ALWAYS follow with
# 20_gh_remix_answers_store_fix.py (store dispatch + errors-map clear).
#
# REUSABLE CELL — paste into browser_exec.

FIBER_HELPERS = """
(() => {
  // Walk up from a react-select input to the Select-level props (onChange + value + options).
  window.__ghProps = function (inpId) {
    const inp = document.querySelector('#' + inpId);
    if (!inp) return null;
    const ctl = inp.closest('.select__control');
    const fk = Object.keys(ctl).find(k => k.startsWith('__reactFiber$'));
    let f = ctl[fk];
    while (f) {
      const p = f.memoizedProps;
      if (p && typeof p.onChange === 'function' && 'value' in p && p.options !== undefined) return p;
      f = f.return;
    }
    return null;
  };
  return 'helpers installed';
})()
"""
print(js(FIBER_HELPERS))

# --- 1. STATIC select: commit an option by exact label (yes/no questions, months,
#        how-heard, gender, country, degree-after-load, etc.) ---
COMMIT_JS = """
(() => {
  const p = window.__ghProps('%s');
  if (!p) return 'no-fiber';
  const want = '%s';
  const opt = (p.options || []).find(o => o.label === want || o.label.startsWith(want));
  if (!opt) return 'no-opt; have: ' + (p.options || []).map(o => o.label.slice(0, 24)).join(' | ').slice(0, 120);
  p.onChange(opt);
  return 'committed:' + opt.label;
})()
"""
# print(js(COMMIT_JS % ('question_69498695', 'No')))          # sponsorship -> No
# print(js(COMMIT_JS % ('start-date-month-0', 'August')))     # month picker
# print(js(COMMIT_JS % ('gender', 'Male')))                   # EEO

# --- 2. ASYNC typeahead (location/school/degree/discipline): call loadOptions
#        DIRECTLY — returns {options:[...], hasMore, additional}. Location options
#        are rich objects (placeName/city/lat/lng); school/degree/discipline are
#        {label,...} rows from GH's catalog API. ---
ASYNC_JS = """
(async () => {
  const p = window.__ghProps('%s');
  if (!p || typeof p.loadOptions !== 'function') return 'no-loadOptions';
  const res = await p.loadOptions('%s');
  return ((res && res.options) || []).map(o => o.label || o.placeName || JSON.stringify(o).slice(0, 40));
})()
"""
# print(js(ASYNC_JS % ('degree--0', 'Associate')))      # -> ["Associate's Degree"]
# print(js(ASYNC_JS % ('candidate-location', 'St. Petersburg')))

# Commit an async result (match on label OR placeName):
COMMIT_OBJ_JS = """
(() => {
  const p = window.__ghProps('%s');
  if (!p) return 'no-fiber';
  const opts = p.options || [];
  const opt = opts.find(o => (o.label || o.placeName || '') === '%s');
  if (!opt) return 'not-in-options; n=' + opts.length;
  p.onChange(opt);
  return 'committed:' + (opt.label || opt.placeName);
})()
"""
# print(js(COMMIT_OBJ_JS % ('candidate-location', 'St. Petersburg, Florida, United States')))
# print(js(COMMIT_OBJ_JS % ('degree--0', "Associate's Degree")))

# --- 3. Value MISSING from the catalog (GH school DB lacks many community
#        colleges): a fabricated {label, value} commits cleanly and renders.
#        Submit-side acceptance unproven — FLAG at review. ---
# js("(() => { const p = window.__ghProps('school--0'); p.onChange({label: 'East Central College', value: 'east-central-college'}); return 'ok'; })()")

# --- 4. READBACK doctrine:
#        - fiber props.value is AUTHORITATIVE (walk same as __ghProps, read .value)
#        - DOM single-value scans MISS (custom renderers) — do not trust absence
#        - the search INPUT fiber reads '' after commit (stale-walk trap: the walk
#          from the input element can hit the input's own fiber first)
#        - the search BUFFER keeps typed text — clear it to reveal the selection:
#   js("(() => { const el = document.querySelector('#school--0'); const s = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set; s.call(el,''); el.dispatchEvent(new Event('input',{bubbles:true})); return 'cleared'; })()")

# --- 5. FAILED METHODS (do not retry on this UI) ---
# - native-setter + input event into the select__input: text duplicates
#   ('United StatesUnited States'), menu stays closed
# - click_at_xy on the control: focuses (is-focused class) but never opens
# - synthetic mousedown/mouseup/click on .select__control: aria-expanded stays false
# - synthetic KeyboardEvent ArrowDown: ignored
# - cdp('Input.dispatchKeyEvent'): browser-harness cdp() itself errors on ALL
#   domains this session (sessionId error) — see snippet 19 for uploads
