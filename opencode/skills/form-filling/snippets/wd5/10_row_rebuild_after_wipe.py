# Use on: wd5 My Experience. Rebuild the work-history section after a wipe.
# PROVEN this cycle (<employer> <req-id>): deleting duplicate rows + section save
# committed an EMPTY work section (full-replacement drop — Review showed
# "Work Experience: No Response"). Rebuilt 10 rows from resume texts; the
# rebuild survived the next save ONLY after the date post-pass (09) bound
# all months/years (freshly-added rows ignore type_text on dates entirely).
#
# Flow per row (keep batches small — browser_exec 50s cap):
#   1. click_add_work()      — Add button INSIDE "Work Experience" section
#                              (walk elements between its heading and "Education").
#   2. Mark the NEW row: last visible textarea -> walk up to a container with
#      >=2 inputs -> dataset.x='wd5target'. Fill via that marker:
#      inputs[0]=title, inputs[1]=company, checkbox=current, textarea=desc
#      — trusted type_text binds these fields on fresh rows (only DATES fail).
#   3. sync_clones(company): any other DOM group for the same company key must
#      carry the identical desc — clones SAVE as separate rows (see 03).
#   4. After all rows: date post-pass with 09_month_spinbutton_fix (click +
#      per-char press_key; expect empty months + "2012" years on fresh rows),
#      then a FULL dump verify (title/company/dates/current-flag/descLen).
#   5. Save and Continue -> forward through steps -> Review render:
#      count /Work Experience \d+/ markers == expected rows. If the section
#      wiped again, repeat the rebuild (state persisted empty; the rebuild
#      recipe is deterministic).
#
# Expected-values driver (resume JSON -> row dicts) is in 04_row_reconcile_template.

def click_add_work():
    import json, time
    r = js("""
(function(){
  var els = [...document.querySelectorAll('h1,h2,h3,h4,div[role=heading],button')].filter(function(e){ return e.offsetParent !== null; });
  var inWork = false, target = null;
  for (var i=0;i<els.length;i++){
    var t = (els[i].innerText||'').trim();
    if (/^Work Experience$/.test(t) && els[i].tagName !== 'BUTTON') { inWork = true; continue; }
    if (inWork && /^Education$/.test(t)) break;
    if (inWork && els[i].tagName === 'BUTTON' && /^(Add|Add Another)$/.test(t)) { target = els[i]; break; }
  }
  if (!target) return 'ADD-NOT-FOUND';
  target.scrollIntoView({block:'center'});
  var rc = target.getBoundingClientRect();
  return JSON.stringify({x: Math.round(rc.x+rc.width/2), y: Math.round(rc.y+rc.height/2)});
})()
""")
    import json as _j
    if not r.startswith('{'):
        return False
    d = _j.loads(r)
    before = int(js("(function(){var n=0;document.querySelectorAll('textarea').forEach(function(t){if(t.offsetParent!==null)n++;});return String(n);})()"))
    click_at_xy(int(d["x"]), int(d["y"]))
    for _ in range(10):
        time.sleep(0.8)
        if int(js("(function(){var n=0;document.querySelectorAll('textarea').forEach(function(t){if(t.offsetParent!==null)n++;});return String(n);})()")) > before:
            return True
    return False

def fill_marked_row(title, company, desc, current=False, fromM=None, fromY=None, toM=None, toY=None):
    import time
    js("""
(function(){
  var tas = [...document.querySelectorAll('textarea')].filter(function(t){ return t.offsetParent !== null; });
  if (!tas.length) return 'NO-TA';
  var c = tas[tas.length-1];
  for (var i=0;i<10 && c;i++){ c = c.parentElement; if (c && c.querySelectorAll('input').length >= 2) { c.dataset.x = 'wd5target'; break; } }
  return 'MARKED';
})()
""")
    def tf(sel_js, text):
        f = js("""
(function(){
  var row = document.querySelector('[data-x=wd5target]');
  if (!row) return 'NO-ROW';
  var el = (function(){ return """ + sel_js + """; })();
  if (!el) return 'NO-EL';
  el.scrollIntoView({block:'center'});
  el.focus();
  if (el.select) el.select();
  return 'OK';
})()
""")
        if f != 'OK':
            return False
        type_text(text)
        press_key("Tab")
        time.sleep(0.3)
        return True

    tf("row.querySelectorAll('input')[0]", title)
    tf("row.querySelectorAll('input')[1]", company)
    if current:
        rc = js("""
(function(){
  var row = document.querySelector('[data-x=wd5target]');
  var cb = row.querySelector('input[type=checkbox]');
  if (!cb) return 'NO-CB';
  cb.scrollIntoView({block:'center'});
  var r = cb.getBoundingClientRect();
  return JSON.stringify({x: Math.round(r.x+r.width/2), y: Math.round(r.y+r.height/2)});
})()
""")
        import json as _j
        if rc.startswith('{'):
            d = _j.loads(rc)
            click_at_xy(int(d["x"]), int(d["y"]))
            time.sleep(0.5)
    tf("row.querySelector('textarea')", desc)
    # DATES: do NOT type here — type_text does not bind fresh-row date inputs.
    # Leave for the 09 post-pass (click + per-char press_key).
    js("(function(){ var r = document.querySelector('[data-x=wd5target]'); if (r) delete r.dataset.x; return 'CLEARED'; })()")
    return True
