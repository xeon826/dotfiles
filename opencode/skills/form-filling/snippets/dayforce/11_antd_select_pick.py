# Use on: Ant Design Select widgets (Dayforce CANDIDATEPORTAL `INPUT[search]` fields).
# PROVEN this cycle (MoneyGram req <req-id> fill — preferredContactMethod, country,
# state, how-heard, education country/state, phone-country rc_select).
#
# FAILURE RECORD (do not retry these):
# - Trusted CDP Input.dispatchMouseEvent click on the .ant-select selector: NO-OP
#   (Dayforce ignores trusted synthetic input entirely — same disease as its Apply button).
# - Trusted dispatchKeyEvent typing into the search input: NO-OP (dropdown never opens).
# - Empty-filter open: dropdown mounts with ZERO options.
# - Exact-click without filtering on long lists: AntD uses an rc-virtual-list —
#   only VISIBLE options exist in the DOM. "United States" sits ~190 rows deep;
#   the picker found only "United States Minor Outlying Islands" / "United States
#   of America" among the rendered 12. Always type-to-filter first.
# - Blind re-open: a leftover OPEN dropdown swallows the first mousedown (toggle).
#   Re-dispatch when no dropdown mounted. (Toggle-CLOSED the dropdown once by
#   re-clicking an already-open select — count dropdowns before re-dispatching.)
#
# PROVEN RECIPE: synthetic mousedown on .ant-select-selector opens the dropdown
# (AntD binds open to mousedown, NOT click); native-setter type-to-filter narrows
# the virtual list; option needs mousedown+click; verify via .ant-select-selection-item.
#
# Exact labels met: "Email" / "Mobile Phone" (contact), "United States of America"
# (country — NOT "United States"), "Job Board: LinkedIn" (how-heard), "🇺🇸 +1" chip.

import json, time

def antd_open(select_input_id):
    opener = ('(function(){ var el = document.getElementById(' + json.dumps(select_input_id)
              + '); var sel = el.closest(".ant-select");'
              + ' var t = sel.querySelector(".ant-select-selector") || sel;'
              + ' t.dispatchEvent(new MouseEvent("mousedown", { bubbles: true, cancelable: true, view: window }));'
              + ' return "d"; })()')
    js(opener)
    time.sleep(0.7)
    n = js('document.querySelectorAll(".ant-select-dropdown:not(.ant-select-dropdown-hidden)").length')
    if n == 0:                      # toggle was swallowed by a leftover dropdown
        js(opener)
        time.sleep(0.7)

def antd_type_filter(select_input_id, filter_text):
    js('(function(){ var el = document.getElementById(' + json.dumps(select_input_id)
       + '); var d = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), "value");'
       + ' d.set.call(el, ' + json.dumps(filter_text) + ');'
       + ' el.dispatchEvent(new Event("input", { bubbles: true })); return "t"; })()')
    time.sleep(1)

def antd_pick_visible(label):
    clicker = ('(function(){ var opts = [...document.querySelectorAll('
               '".ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option")];'
               ' var hit = opts.find(function(o){ return (o.textContent||"").trim().toLowerCase() === '
               + json.dumps(label.lower()) + '; });'
               ' if (!hit) return "nomatch: " + opts.slice(0,8).map(function(o){'
               ' return (o.textContent||"").trim(); }).join(",");'
               ' hit.dispatchEvent(new MouseEvent("mousedown", { bubbles: true }));'
               ' hit.click(); return "ok"; })()')
    return js(clicker)

def antd_display(select_input_id):
    return js('(function(){ var el = document.getElementById(' + json.dumps(select_input_id)
              + '); var s = el.closest(".ant-select");'
              + ' var it = s ? s.querySelector(".ant-select-selection-item") : null;'
              + ' return it ? it.textContent.trim() : "(empty)"; })()')

def pick_filter(select_input_id, label, filter_text=None):
    """Full recipe. Returns 'ok | display=<committed value>' — read display, not the click result."""
    antd_open(select_input_id)
    antd_type_filter(select_input_id, filter_text or label)
    res = antd_pick_visible(label)
    time.sleep(0.4)
    return res + " | display=" + str(antd_display(select_input_id))

# Example:
# pick_filter("jobPostingApplication_personalInfo_countryCode", "United States of America", "United States")
