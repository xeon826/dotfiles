# Use on: wd5 Application Questions step. Map every form Select One widget to its
# full question text. CRITICAL: exclude header UI dropdowns (language picker,
# account menu) — they render above y≈250 in the viewport and sit outside the
# form region. Do NOT index by position alone; different widgets can collide at
# the same coords after scrollIntoView centers each at viewport middle.
import json

r = js("""
(function(){
  var out = [];
  var seen = [];
  document.querySelectorAll('button').forEach(function(b){
    if (b.offsetParent === null) return;
    var t = (b.innerText||'').trim();
    if (t !== 'Select One' && !/^(Yes|No)/.test(t)) return;
    var rc = b.getBoundingClientRect();
    if (rc.width > 0 && rc.width < 600 && rc.y > 250) seen.push(b);
  });
  seen.forEach(function(b, i){
    var c = b, qtext = null;
    for (var k=0;k<8 && c;k++){
      c = c.parentElement;
      if (c && c.innerText && c.innerText.length > 25 && (/\\?|\\*/.test(c.innerText))) { qtext = c.innerText.replace(/\\n+/g,' ').slice(0,250); break; }
    }
    var rc = b.getBoundingClientRect();
    out.push({i: i, val: (b.innerText||'').trim().slice(0,30), x: Math.round(rc.x+rc.width/2), y: Math.round(rc.y+rc.height/2), q: qtext});
  });
  // free-text inputs on this step (comp expectation fields etc.)
  var inputs = [];
  document.querySelectorAll('input[type=text],textarea').forEach(function(e){
    if (e.offsetParent === null) return;
    var c = e, q = null;
    for (var k=0;k<6 && c;k++){ c = c.parentElement; if (c && c.innerText && c.innerText.length > 15) { q = c.innerText.replace(/\\n+/g,' ').slice(0,120); break; } }
    inputs.push({dai: e.dataset.automationId||'', val: (e.value||'').slice(0,40), q: q});
  });
  return JSON.stringify({selects: out, inputs: inputs});
})()
""")
print(r)
# Then decide answers from the answer bank / playbook BEFORE selecting.
