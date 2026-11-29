# Use on: any web form. First cell after (re)connecting to a page.
# Confirms the tab is visible (submits silently no-op when hidden), scans
# required-but-empty controls, visible error alerts, and footer action buttons.
print(page_info())

r = js("""
(function(){
  var out = {vis: document.visibilityState, url: location.pathname.slice(-70)};
  var bad = [];
  document.querySelectorAll('[aria-required=true]').forEach(function(e){
    if (e.tagName !== 'INPUT' && e.tagName !== 'TEXTAREA') return;
    var v = (e.value || '').trim();
    if (e.type === 'checkbox' || e.type === 'radio') { if (!e.checked) bad.push((e.dataset.automationId||e.name||'?')+':unchecked'); return; }
    if (!v) bad.push((e.dataset.automationId||e.id||e.name||'?')+':'+e.type);
  });
  out.bad = bad;
  var errs = [];
  document.querySelectorAll('[role=alert]').forEach(function(e){
    if (e.offsetParent === null) return;
    var t = (e.innerText||'').trim();
    if (t) errs.push(t.slice(0,90));
  });
  out.errs = errs.slice(0,6);
  var btns = [];
  document.querySelectorAll('button').forEach(function(b){
    if (b.offsetParent === null) return;
    var t = (b.innerText||'').trim();
    if (t) btns.push((b.dataset.automationId||'')+'|'+t.slice(0,40));
  });
  out.btns = btns.slice(-8);
  return JSON.stringify(out);
})()
""")
print(r)
