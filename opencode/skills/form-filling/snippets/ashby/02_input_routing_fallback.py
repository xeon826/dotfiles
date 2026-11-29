# Ashby 02 — input-routing-death fallback (browser-harness, <employer> this cycle)

# When trusted input dies: probe FIRST, then fill through the working surface.
# Symptom this session: Input.dispatchMouseEvent clicks AND dispatchKeyEvent keystrokes
# both INERT (zero page events, activeElement stuck on BODY) while type_text
# (Input.insertText) routes fine and cdp() DOM.* works. Contrast: the <employer> session
# the same day had trusted clicks WORKING — routing is per-session, always probe.

import json, time

def ev(expr, tries=3):
    """Evaluate with retry — Ashby re-renders on fills and can transiently throw."""
    for _ in range(tries):
        res = cdp("Runtime.evaluate", expression=expr, returnByValue=True)
        r = res.get("result", {})
        if "value" in r: return json.loads(r["value"])
        time.sleep(0.6)
    raise RuntimeError("evaluate kept failing: " + str(r)[:200])

# --- STEP 1: routing probe (install listeners, fire one mouse + one key event) ---
ev("window.__probe = []; ['mousedown','keydown'].forEach(t => document.addEventListener(t, e => window.__probe.push(t)), true); 'ok'")
cdp("Input.dispatchMouseEvent", type="mousePressed", x=10, y=10, button="left", clickCount=1)
cdp("Input.dispatchMouseEvent", type="mouseReleased", x=10, y=10, button="left", clickCount=1)
cdp("Input.dispatchKeyEvent", type="rawKeyDown", key="Enter", code="Enter", windowsVirtualKeyCode=13)
time.sleep(0.4)
routing = ev("JSON.stringify(window.__probe)")
# []          -> mouse AND key events dead -> use the fallback below
# ['keydown'] -> keys work, mouse dead -> keyboard navigation viable
# both        -> trusted input works (<employer>-style session)

# --- STEP 2: text fields = JS focus + select + type_text ---
def type_into(sel, text):
    d = ev("""
(() => { const el = document.querySelector('%s');
  if (!el) return JSON.stringify({err: 'not found'});
  el.scrollIntoView({block: 'center'});
  el.focus();
  if (el.select) el.select(); else el.setSelectionRange(el.value.length, el.value.length);
  return JSON.stringify({ok: document.activeElement === el});
})()""" % sel)
    if 'err' in d: return {'sel': sel, 'err': d['err']}
    if text: type_text(text)
    v = cdp("Runtime.evaluate", expression="document.querySelector('%s').value" % sel, returnByValue=True)["result"]["value"]
    return {'sel': sel[:30], 'ok': v == text}

# --- STEP 3: buttons/toggles/typeahead options = React-fiber onClick ---
def fiber_click(el):
    """Invoke the element's own React onClick — commits Ashby aria-pressed toggles,
    typeahead options, and button picks with no trusted click."""
    ev("""
(() => { const el = arguments[0]; })()""" if False else """
((el) => {
  const pk = Object.keys(el).find(k => k.startsWith('__reactProps$'));
  if (!pk || typeof el[pk].onClick !== 'function') throw new Error('no fiber onClick');
  el[pk].onClick({preventDefault(){}, stopPropagation(){}, target: el, currentTarget: el});
})(
(() => {
  const list = document.querySelector('[role="listbox"]');
  if (!list) return document.querySelector('button[aria-pressed="false"]');
  return [...list.querySelectorAll('[role="option"]')]
    .find(o => o.getAttribute('aria-selected') === 'true' || (o.className||'').toString().includes('_active_'));
})()
)""")

# --- STEP 4: uploads (DOM.* working this session; DataTransfer b64 when it isn't) ---
doc = cdp("DOM.getDocument", depth=1)
q = cdp("DOM.querySelectorAll", nodeId=doc["root"]["nodeId"], selector="input[type=file]")
for nid in q["nodeIds"]:
    d = cdp("DOM.describeNode", nodeId=nid)  # depth=1 nodes carry NO attributes
    a = dict(zip(d["node"].get("attributes", [])[::2], d["node"].get("attributes", [])[1::2]))
    if a.get("id") == "_systemfield_resume":
        cdp("DOM.setFileInputFiles", files=["/abs/Resume-<applicant-surname>.pdf"], nodeId=nid)
# staging proof = dropzone text swaps to "<filename> / Replace"

# --- GOTCHAS ---
# - Digit-leading UUID ids are INVALID CSS #shorthand ("#98926fbd..." -> SyntaxError);
#   always select via '[id="..."]'.
# - js() helper returns {} for raw object returns — JSON.stringify inside the page,
#   json.loads in Python.
# - Typeahead commit verification: the visible input can keep the typed text after a
#   failed Enter (listbox still open = not committed). Commit via fiber onClick on the
#   active option; success = full option string in the input + listbox gone.
# - Full recipe + per-field answers: SKILL.md §7 Ashby bullet, this cycle <employer> fill.
