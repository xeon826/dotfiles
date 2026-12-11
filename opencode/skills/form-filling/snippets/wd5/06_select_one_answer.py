# Use on: wd5 Application Questions. Answer one mapped Select One (from 05_select_one_map.py)
# by its index in the mapped list: click to open, read rendered options, trusted-click
# the target, verify the chip text. PROVEN this cycle (<employer> <req-id>): open ->
# [role=option] enumeration -> exact-text option click bound the answer (verified by
# the forward Review render: work-auth Yes, sponsorship No, agency No, contact Email).
# CAVEATS (both hit us):
# - The listbox may fail to mount on the first open after a re-render (empty
#   [role=option] set) — re-click open or ArrowDown while focused, wait ~1.5s.
# - Do NOT verify via ancestor-question-text chip anchors: a shared section
#   container (or the "Errors Found" panel quoting question text verbatim) makes
#   the anchor match the WRONG button (we read "No" for an Email answer). The
#   authoritative verification is the forward Review render.
import json, time

def select_one_answer(sel, option_text):
    expr = """
(function(){
  var idx = """ + str(sel["i"]) + """;
  var out = [];
  var seen = [];
  document.querySelectorAll('button').forEach(function(b){
    if (b.offsetParent === null) return;
    var t = (b.innerText||'').trim();
    if (t !== 'Select One' && !/^(Yes|No)/.test(t)) return;
    var rc = b.getBoundingClientRect();
    if (rc.width > 0 && rc.width < 600 && rc.y > 250) seen.push(b);
  });
  var b = seen[idx];
  if (!b) return 'BTN-NOT-FOUND';
  b.scrollIntoView({block:'center'});
  var rc = b.getBoundingClientRect();
  return JSON.stringify({x: rc.x+rc.width/2, y: rc.y+rc.height/2});
})()
"""
    rr = js(expr)
    if not rr.startswith('{'):
        print("open failed:", rr); return False
    d = json.loads(rr)
    click_at_xy(int(d["x"]), int(d["y"]))
    time.sleep(1.2)
    # find and click the target option among freshly mounted [role=option] nodes
    opts = js("""
(function(){
  var target = """ + json.dumps(option_text) + """;
  var found = null;
  document.querySelectorAll('[role=option]').forEach(function(e){
    if (found || e.offsetParent === null) return;
    if ((e.innerText||'').trim() === target) {
      var rc = e.getBoundingClientRect();
      found = {x: Math.round(rc.x+rc.width/2), y: Math.round(rc.y+rc.height/2)};
    }
  });
  var all = [];
  document.querySelectorAll('[role=option]').forEach(function(e){ if (e.offsetParent !== null) all.push((e.innerText||'').trim().slice(0,60)); });
  return JSON.stringify({found: found, all: all});
})()
""")
    print("options:", opts)
    o = json.loads(opts)
    if not o["found"]:
        press_key("Escape"); time.sleep(0.5)
        return False
    click_at_xy(o["found"]["x"], o["found"]["y"])
    time.sleep(0.8)
    # verify chip: re-map and read the value at this index
    v = js("""
(function(){
  var idx = """ + str(sel["i"]) + """;
  var seen = [];
  document.querySelectorAll('button').forEach(function(b){
    if (b.offsetParent === null) return;
    var t = (b.innerText||'').trim();
    if (t !== 'Select One' && !/^(Yes|No)/.test(t)) return;
    var rc = b.getBoundingClientRect();
    if (rc.width > 0 && rc.width < 600 && rc.y > 250) seen.push(b);
  });
  return seen[idx] ? (seen[idx].innerText||'').trim().slice(0,40) : 'NOT-FOUND';
})()
""")
    print("chip:", v)
    return option_text in v
