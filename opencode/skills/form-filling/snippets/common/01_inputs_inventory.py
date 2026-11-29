# Use on: any web form. Dump every visible input/textarea with its data-automation-id,
# type, and current value — the raw material for reconstructing row structure and
# reconciling against source-of-truth data (e.g. a resume document).
# TIP: rows usually repeat their DAI per instance (e.g. dateSectionMonth-input in
# every row) — scope queries to a row container found by walking up from a unique
# value (company name, school name) until it contains the field you need.
r = js("""
(function(){
  var out = [];
  document.querySelectorAll('input,textarea').forEach(function(e){
    if (e.type === 'hidden') return;
    var v = e.type === 'checkbox' ? (e.checked ? 'CHECKED' : 'unchecked') : (e.value||'');
    out.push([e.tagName, e.dataset.automationId||'', e.type||'text', v.slice(0,45)]);
  });
  return JSON.stringify(out);
})()
""")
print(r)
