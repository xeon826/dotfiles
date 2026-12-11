# Use on: Dayforce CANDIDATEPORTAL buttons + apply flow. PROVEN this cycle
# (MoneyGram req <req-id> — Apply button, "Apply without an Account", wizard Next/
# Previous/Submit, acknowledgment checkbox).
#
# FAILURE RECORD (do not retry on Dayforce):
# - Trusted CDP clicks (click_at_xy at verified elementFromPoint coordinates,
#   Input.dispatchMouseEvent pressed+released): SILENT NO-OP. The element under
#   the cursor IS the right SPAN, no overlay covers it, the click simply does
#   nothing — cookie-banner Accept, cookie dismissed, Apply all confirmed inert.
# - Trusted keystrokes (Input.dispatchKeyEvent per-char): dropdown never opens.
#
# PROVEN RECIPE: JS-level events work everywhere — b.click() on buttons, and for
# AntD Selects synthetic MouseEvent("mousedown") on .ant-select-selector (AntD
# binds dropdown-open to MOUSEDOWN, not click; a plain .click() alone does NOT
# open it). JS .click() works fine on AntD radio inputs (screener Yes/No).
#
# Flow: job page "Apply for <title>" -> body gains "Apply without an Account |
# Already Have an Account?" -> click the no-account button -> form route
# /apply/manualApplication. NO ACCOUNT = NO server-side draft — a browser death
# before Submit means a full re-fill; submit in the same session.

import json, time

def js_click_button(text_re):
    return js('(function(){ var b = [...document.querySelectorAll("button, a")].find(function(x){'
              ' return /' + text_re + '/i.test(x.textContent||""); });'
              ' if (!b) return "notfound"; b.click();'
              ' return "clicked: " + (b.textContent||"").trim().slice(0,50); })()')

def antd_open_by_mousedown(select_input_id):
    js('(function(){ var el = document.getElementById(' + json.dumps(select_input_id) + ');'
       ' var sel = el.closest(".ant-select");'
       ' var t = sel.querySelector(".ant-select-selector") || sel;'
       ' t.dispatchEvent(new MouseEvent("mousedown", { bubbles: true, cancelable: true, view: window }));'
       ' t.dispatchEvent(new MouseEvent("mouseup", { bubbles: true }));'
       ' t.dispatchEvent(new MouseEvent("click", { bubbles: true })); return "d"; })()')
    time.sleep(1)
    return js('document.querySelectorAll(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").length')

def click_radio_in_formitem(label_re, want_index=None):
    """Answer a Yes/No radio group: find the form-item whose label matches,
    click the radio at index 0 (Yes) or 1 (No), verify .checked."""
    js_code = ('(function(){ var items = document.querySelectorAll(".ant-form-item"); var res = null;'
               ' items.forEach(function(it){ if (res) return;'
               ' var lab = it.querySelector(".ant-form-item-label");'
               ' if (!lab || !/' + label_re + '/i.test(lab.textContent)) return;'
               ' var radios = it.querySelectorAll("input[type=radio]");'
               ' if (radios.length !== 2) return;'
               ' var t = radios[' + str(want_index) + '];'
               ' if (!t.checked) t.click();'
               ' res = "checked=" + t.checked + " label=" + (t.closest("label")||{}).textContent; })();'
               ' return res || "notfound"; })()')
    return js(js_code)

# Example:
# js_click_button("Apply without an Account")
# js_click_button("^Next$"); js_click_button("^Previous$"); js_click_button("^Submit$")
# click_radio_in_formitem("legally authorized", 0)   # Yes
# click_radio_in_formitem("visa sponsorship", 1)     # No
