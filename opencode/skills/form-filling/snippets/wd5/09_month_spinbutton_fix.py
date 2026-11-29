# Use on: wd5 date fields (From/To MM/YYYY). PROVEN 2026-11-28 (Allstate R37059 fill).
#
# FAILURE RECORD (do not retry these):
# - type_text into a date spininput: silently IGNORED — value unchanged even
#   pre-blur while the input reports focus (js el.focus() + type_text("2026")
#   left the year at its "2012" default on ALL freshly-added rows).
# - js value-setter + synthetic events: does not bind wd5 React state (Save
#   loses it) — same disease as textareas.
#
# PROVEN RECIPE (binds on freshly-added AND prefilled rows):
#   1. js: locate the input by row key (company value -> ancestor group ->
#      input[data-automation-id=dateSectionMonth-input|dateSectionYear-input][slot]),
#      scrollIntoView, return getBoundingClientRect center.
#   2. click_at_xy(cx, cy)  — the click hits the DIV.dateSection*-display overlay
#      and lands focus on the real input (verified: activeElement === input).
#   3. Clear existing digits: press_key("BackSpace") x len(current value).
#   4. Type per char: press_key(ch) for each character of the target
#      ("2026" -> '2','0','2','6'), ~0.12s apart. Single-char trusted key events
#      bind; whole-string insert does not.
#   5. Read back via js and compare; retry the click+clear+type loop up to 2x.
#
# Field map inside a row group: dateSectionMonth-input [0]=From [1]=To,
# dateSectionYear-input [0]=From [1]=To. Current-role rows have no To inputs.
#
# Post-pass doctrine still applies: re-verify ALL date fields after any
# Save/section re-render; months can reset on re-render (see 03_row_clone_scrub).

import json, time

def field_rect(company, copy_n, slot, kind):
    """kind: 'M' month | 'Y' year. slot: 0=From, 1=To. copy_n: 0=first DOM group, 1=second."""
    dai = 'dateSectionMonth-input' if kind == 'M' else 'dateSectionYear-input'
    return js("""
(function(){
  var key = """ + json.dumps(company) + """;
  var n = """ + str(copy_n) + """;
  var slot = """ + str(slot) + """;
  var dai = """ + json.dumps(dai) + """;
  var seen = 0, res = null;
  document.querySelectorAll('input').forEach(function(e){
    if (res || e.type !== 'text' || e.value !== key || e.offsetParent === null) return;
    var c = e, grp = null;
    for (var i=0;i<8 && c;i++){ c = c.parentElement; if (c && c.querySelector('textarea')) { grp = c; break; } }
    if (!grp) return;
    if (seen === n) {
      var el = grp.querySelectorAll('input[data-automation-id=' + dai + ']')[slot];
      if (el) {
        el.scrollIntoView({block:'center'});
        var r = el.getBoundingClientRect();
        res = {x: Math.round(r.x+r.width/2), y: Math.round(r.y+r.height/2), cur: el.value};
      }
    }
    seen++;
  });
  return res ? JSON.stringify(res) : 'NOT_FOUND';
})()
""")

def read_field(company, copy_n, slot, kind):
    dai = 'dateSectionMonth-input' if kind == 'M' else 'dateSectionYear-input'
    return js("""
(function(){
  var key = """ + json.dumps(company) + """;
  var n = """ + str(copy_n) + """;
  var slot = """ + str(slot) + """;
  var dai = """ + json.dumps(dai) + """;
  var seen = 0, res = null;
  document.querySelectorAll('input').forEach(function(e){
    if (res || e.type !== 'text' || e.value !== key || e.offsetParent === null) return;
    var c = e, grp = null;
    for (var i=0;i<8 && c;i++){ c = c.parentElement; if (c && c.querySelector('textarea')) { grp = c; break; } }
    if (!grp) return;
    if (seen === n) {
      var el = grp.querySelectorAll('input[data-automation-id=' + dai + ']')[slot];
      if (el) res = el.value;
    }
    seen++;
  });
  return res === null ? 'NOT_FOUND' : res;
})()
""")

def fix_date_field(company, copy_n, slot, kind, target):
    if read_field(company, copy_n, slot, kind) == target:
        return True
    for attempt in range(2):
        r = field_rect(company, copy_n, slot, kind)
        if not r.startswith('{'):
            return False
        d = json.loads(r)
        click_at_xy(int(d["x"]), int(d["y"]))
        time.sleep(0.6)
        cur = read_field(company, copy_n, slot, kind) or ""
        for _ in range(len(cur)):
            press_key("BackSpace")
            time.sleep(0.12)
        for ch in str(target):
            press_key(ch)
            time.sleep(0.12)
        time.sleep(0.3)
        if read_field(company, copy_n, slot, kind) == target:
            return True
    return False

# Example: fix From month+year on the first DOM group of a row
# fix_date_field("365 Retail Markets", 0, 0, "M", "12")
# fix_date_field("365 Retail Markets", 0, 0, "Y", "2022")
