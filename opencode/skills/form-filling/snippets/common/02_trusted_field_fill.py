# Use on: any web form with React-controlled inputs (ATS SPAs, wd5, greenhouse...).
# Trusted fill: JS focus + select-all (selection is inert), then REAL keystrokes via
# type_text so onChange fires — native JS value assignment does NOT persist through
# saves on many ATS textareas. Always blur (Tab) and read back to verify.
import json, time

def js_focus(selector_desc):
    # selector_desc: JS expression string returning the element, e.g.
    #   "document.querySelector('textarea[aria-label=Summary]')"
    expr = """
(function(){
  var el = (function(){ return """ + selector_desc + """; })();
  if (!el || el.offsetParent === null) return 'NOT_FOUND';
  el.scrollIntoView({block:'center'});
  el.focus();
  if (el.select) el.select();
  var rc = el.getBoundingClientRect();
  return JSON.stringify({ok:1, oldLen:(el.value||'').length, old:(el.value||'').slice(0,40)});
})()
"""
    return js(expr)

def trusted_fill(selector_desc, text, expect_exact=True):
    f = js_focus(selector_desc)
    print("focus:", f)
    if f == 'NOT_FOUND':
        return False
    type_text(text)
    press_key("Tab")
    time.sleep(0.5)
    # read-back verify
    v = js("""
(function(){
  var el = (function(){ return """ + selector_desc + """; })();
  if (!el) return 'NOT_FOUND';
  return JSON.stringify({len:(el.value||'').length, tail:(el.value||'').slice(-30)});
})()
""")
    ok = v != 'NOT_FOUND' and json.loads(v)["len"] == len(text)
    print("verify:", v, "expectLen:", len(text), "OK" if ok else "MISMATCH")
    return ok

# Example (wd5 role-description textarea inside the row whose company input
# has a given value):
#   sel = ("(function(){var c=null;document.querySelectorAll('input').forEach(function(e){"
#          "if (!c && e.value==='<employer>' && e.offsetParent!==null){var p=e;"
#          "for(var i=0;i<8&&p;i++){p=p.parentElement;if(p&&p.querySelector('textarea')){c=p.querySelector('textarea');break;}}}});return c;})()")
#   trusted_fill(sel, "New description text...\n- bullet one\n- bullet two")
