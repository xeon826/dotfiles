# Use on: Workday wd5 (and any form that renders row/field DOM twice).
# wd5 renders each work/education row TWICE: the live controlled copy and a stale
# uncontrolled clone (clone keeps old values after live-copy edits; innerText shows
# rows only once — the clone LOOKS non-rendered). PROVEN this cycle: both copies
# SAVE AS SEPARATE ROWS — a 10-row prefilled section saved as 20 identical rows on
# the Review screen. Scrub BOTH copies with identical values (mandatory, not just
# "safe"), then expect doubled saved rows: count on the forward Review render,
# dedupe via per-row scoped Delete buttons (see 10_row_rebuild_after_wipe.py for
# the trap: deleting dupes + section save can WIPE the whole work section).
#
# Pattern: find Nth visible copy of a row by a unique key value in one of its
# inputs (company/school name), focus the target field, trusted-fill, verify.
import json, time

def js_focus_n(key_value, n, kind):
    """kind: 'title' (first text input) | 'fromMonth' | 'textarea' | 'any_selector'
    n: 0 = live copy, 1 = clone copy."""
    expr = """
(function(){
  var key = """ + json.dumps(key_value) + """;
  var n = """ + json.dumps(n) + """;
  var kind = """ + json.dumps(kind) + """;
  var seen = 0, res = null;
  document.querySelectorAll('input').forEach(function(e){
    if (res || e.type !== 'text' || e.value !== key || e.offsetParent === null) return;
    var c = e, row = null;
    for (var i=0;i<8 && c;i++){ c = c.parentElement; if (c && c.querySelector('textarea')) { row = c; break; } }
    if (!row) return;
    if (seen === n) {
      if (kind === 'title') { var t = row.querySelector('input'); if (t) { t.focus(); t.select(); res = {ok:1, old: t.value.slice(0,50)}; } }
      else if (kind === 'fromMonth') { var m = row.querySelectorAll('input[data-automation-id=dateSectionMonth-input]')[0]; if (m) { m.focus(); m.select(); res = {ok:1, old: m.value}; } }
      else if (kind === 'textarea') { var ta = row.querySelector('textarea'); if (ta) { ta.focus(); ta.select(); res = {ok:1, oldLen: (ta.value||'').length}; } }
    }
    seen++;
  });
  return res ? JSON.stringify(res) : 'NOT_FOUND';
})()
"""
    return js(expr)

def js_verify_n(key_value, n):
    expr = """
(function(){
  var key = """ + json.dumps(key_value) + """;
  var n = """ + json.dumps(n) + """;
  var seen = 0, res = null;
  document.querySelectorAll('input').forEach(function(e){
    if (res || e.type !== 'text' || e.value !== key || e.offsetParent === null) return;
    var c = e, row = null;
    for (var i=0;i<8 && c;i++){ c = c.parentElement; if (c && c.querySelector('textarea')) { row = c; break; } }
    if (!row) return;
    if (seen === n) {
      var ins = row.querySelectorAll('input');
      var m = row.querySelectorAll('input[data-automation-id=dateSectionMonth-input]');
      var ta = row.querySelector('textarea');
      res = {title: ins[0] ? ins[0].value.slice(0,45) : '?', fromM: m[0]?m[0].value:'?', descLen: ta ? (ta.value||'').length : 0};
    }
    seen++;
  });
  return res ? JSON.stringify(res) : 'NOT_FOUND';
})()
"""
    return js(expr)

def scrub_row(key_value, title=None, from_month=None, desc=None):
    for n in (0, 1):  # live copy first, then clone
        if title is not None:
            print(key_value, "copy", n, "title:", js_focus_n(key_value, n, "title"))
            type_text(title); press_key("Tab"); time.sleep(0.3)
        if from_month is not None:
            print(key_value, "copy", n, "month:", js_focus_n(key_value, n, "fromMonth"))
            type_text(from_month); press_key("Tab"); time.sleep(0.3)
        if desc is not None:
            print(key_value, "copy", n, "desc:", js_focus_n(key_value, n, "textarea"))
            type_text(desc); press_key("Tab"); time.sleep(0.4)
        print(key_value, "copy", n, "verify:", js_verify_n(key_value, n))

# Example:
# scrub_row("<employer>", title="Data Platform Engineer", desc="Intro line.\n- bullet")
