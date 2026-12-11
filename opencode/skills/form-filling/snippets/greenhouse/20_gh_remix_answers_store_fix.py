# Greenhouse NEW UI (remix-css): answers-store dispatch fix — the REQUIRED follow-up
# to 18_react_select_fiber.py. Proven this cycle <employer> #<tracker-row> (Josh's Submit got
# "This field is required." on ALL 12 question selects even though every control
# DISPLAYED its committed value).
#
# WHY: the fiber props.onChange commit (snippet 18) only updates the react-select
# consumer's display state. GH's authoritative answers store is a useState hook on
# the form component whose values must be STRINGS (the Field component normalizes
# options via C: option -> option.value.toString(); multi -> array of strings).
# Store keys: question_* plus first_name/last_name/email/phone/location/latitude/
# longitude/country_short_name/resume/resume_text/cover_letter/cover_letter_text/
# veteran_status/race. A sibling useState hook holds the validation errors map
# ({question_x: "This field is required.", ...}). Submit-time validation reads the
# STORE, not the displays.
#
# FIX: locate both hooks from any question input's fiber (memoizedState chain:
# answers = object containing 'first_name'; errors = object containing
# question_<id> keys with "required" strings), then queue.dispatch the corrected
# answers object (spread preserves File refs for resume/cover_letter) and dispatch
# {} on the errors hook.
#
# PROVEN UPDATE (this cycle <employer> #<tracker-row>): direct `ansNode.memoizedState = fixed`
# assignment reads back correct but is CLOBBERED by the next React re-render (any
# change event triggers one) — Submit then flagged required selects 'not populated'
# though displays looked filled. MUST dispatch: `ansNode.queue.dispatch(prev =>
# Object.assign({}, prev, fixes))` + errors hook `queue.dispatch(() => ({}))`.
# Re-verify store keys after ANY subsequent DOM interaction.

# REUSABLE CELL — paste into browser_exec. Replaces '<id>' with any question input id.

FIX = """
(() => {
  const inp = document.getElementById('<id>');
  const fk = Object.keys(inp).find(k => k.startsWith('__reactFiber'));
  let f = inp[fk], ansNode = null, errNode = null;
  for (let i = 0; i < 60 && f; i++) {
    let h = f.memoizedState;
    while (h) {
      const s = h.memoizedState;
      if (s && typeof s === 'object') {
        if (!ansNode && 'first_name' in s) ansNode = h;
        if (!errNode && ('question_69498689' in s) && typeof s.question_69498689 === 'string'
            && /required/i.test(String(s.question_69498689))) errNode = h;
      }
      h = h.next;
    }
    if (ansNode && errNode) break;
    f = f.return;
  }
  if (!ansNode) return 'ANS STORE NOT FOUND';
  // Values MUST be strings (Field normalizer C contract: option.value.toString()).
  const fixed = Object.assign({}, ansNode.memoizedState, {
    question_69498688: '1', question_69498689: '0', question_69498690: '<posting-id>',
    question_69498691: '<posting-id>', question_69498692: '<posting-id>', question_69498693: '<posting-id>',
    question_69498694: '1', question_69498695: '0', question_69498696: '<posting-id>',
    question_69498697: '<posting-id>', question_69498698: '0', question_69498699: '0'
  });
  ansNode.queue.dispatch(fixed);
  if (errNode) errNode.queue.dispatch({});
  return 'dispatched';
})()
"""
print(js(FIX.replace('<id>', 'question_69498688')))

# VERIFY: DOM must show zero [class*="--error"] blocks, zero [aria-invalid="true"],
# and every question select must still render its label in .select__single-value.
CHECK = """
(() => {
  const errs = document.querySelectorAll('[class*="--error"]').length;
  const inv = document.querySelectorAll('[aria-invalid="true"]').length;
  const vals = [];
  for (let n = 69498688; n <= 69498699; n++) {
    const inp = document.getElementById('question_' + n);
    const sv = inp && inp.closest('.select__control')
      && inp.closest('.select__control').querySelector('.select__single-value');
    vals.push('q' + n + '=' + (sv ? sv.textContent.trim().slice(0, 30) : 'NONE'));
  }
  return JSON.stringify({errBlocks: errs, ariaInvalid: inv, vals});
})()
"""
print(js(CHECK))
