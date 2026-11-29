# Use on: every wd5 wizard step. Click Save and Continue with FRESH coordinates,
# wait through the step transition, then confirm the new step from the progress
# labels ("completed step N of 5" / "current step N of 5"). Post-save scans can
# catch the page mid-transition (headings unmounted) — sleep and re-scan.
import json, time

rect = js("""
(function(){
  var b = document.querySelector('[data-automation-id=pageFooterNextButton]');
  if (!b) return 'null';
  b.scrollIntoView({block:'center'});
  var r = b.getBoundingClientRect();
  return JSON.stringify({x: r.x + r.width/2, y: r.y + r.height/2, txt: (b.innerText||'').trim()});
})()
""")
print("BTN:", rect)
d = json.loads(rect)
click_at_xy(int(d["x"]), int(d["y"]))
time.sleep(4)

r2 = js("""
(function(){
  var out = {};
  var lbls = [];
  document.querySelectorAll('label').forEach(function(e){
    if (e.offsetParent === null) return;
    var t = (e.innerText||'').trim().replace(/\\n/g,' ');
    if (/step \\d of 5|step \\d/.test(t) || /My Information|My Experience|Application Questions|Voluntary Disclosures|Review/.test(t)) lbls.push(t.slice(0,60));
  });
  out.steps = lbls.slice(0,10);
  var errs = [];
  document.querySelectorAll('[role=alert]').forEach(function(e){
    if (e.offsetParent === null) return;
    var t = (e.innerText||'').trim();
    if (t) errs.push(t.slice(0,90));
  });
  out.errs = errs.slice(0,5);
  return JSON.stringify(out);
})()
""")
print("STEP-STATE:", r2)
