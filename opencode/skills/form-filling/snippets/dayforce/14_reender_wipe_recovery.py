# Use on: Dayforce wizard instability — re-render wipes + verification doctrine.
# PROVEN 2026-11-29 (MoneyGram req 677 — recovered a wiped contact block, a
# clobbered address field, and a clobbered work-history row; verified via
# back-nav committed review before submit).
#
# THE DISEASE: section re-renders (uploads, Add-row clicks, parse events) can
# WIPE uncommitted AntD field state:
#   - confirmEmail, linkedInURL, postalCode found EMPTY after re-renders
#   - address1 CLOBBERED with resume-parse garbage ("SENIOR SOFTWARE" — the
#     parser ate the resume title into the address line)
#   - AntD select picks (contact method, state, how-heard) reverted to empty
# Required fields get caught by Next-validation; OPTIONAL fields (address,
# LinkedIn, zip) are NOT validated and can be silently empty at Submit.
#
# PROVEN DOCTRINE:
#   1. Fill a section, then ADVANCE IMMEDIATELY (Next). No Add/upload actions
#      between fill and advance.
#   2. Validation on Next = the required-field check. For optional fields,
#      verify on the BACK-NAV COMMITTED REVIEW: Previous renders the step's
#      committed values as TEXT (inputs unmount; the editing scaffold returns
#      only after an Add click). Next back re-mounts cleanly, state persists.
#   3. The Submit-step acknowledgment checkbox is CLIENT-SIDE — re-check after
#      ANY re-render (re-check id jobPostingApplication_userAcknowledged).
#   4. Add-row indexes JUMP (new row came up as workHistory_10 after ~5 parsed
#      rows) — enumerate ids after every Add, never assume the next index.
#   5. The resume parser seeds work-history rows AND clobbers personal fields —
#      after Import Resume / any parse event, dump every personalInfo_* value.
#   6. "Apply without an Account" = NO account, NO server-side draft. If the
#      browser dies pre-Submit, it is a full re-fill.
#   7. The Submit step renders NO application review — just the acknowledgment.
#      Review lives on back-nav (Candidate Info renders committed text; skip
#      re-reading inputs there — they are unmounted; read body text).

import json, time

def dump_personal_info():
    """Post-parse/post-render wipe check. Returns 'email=... ;; confirm=...'."""
    js_code = ('(function(){ var g = function(k){ var el = document.getElementById('
               '"jobPostingApplication_personalInfo_" + k); return el ? String(el.value) : "GONE"; };'
               ' var out = ["email","confirmEmail","firstName","lastName","linkedInURL",'
               '"mobilePhone","address1","city","postalCode"].map(function(k){'
               ' return k + "=" + g(k).slice(0, 30); }); return out.join(" ;; "); })()')
    return js(js_code)

def refill_fields(value_map):
    """value_map: {'confirmEmail': 'x@y.z', ...} keyed by personalInfo suffix.
    Native setter + input/change (single-line inputs bind fine on Dayforce)."""
    pairs = json.dumps(value_map)
    js_code = ('(function(){ var vals = ' + pairs + '; var out = [];'
               ' Object.keys(vals).forEach(function(k){'
               ' var el = document.getElementById("jobPostingApplication_personalInfo_" + k);'
               ' if (!el) { out.push(k + ":GONE"); return; }'
               ' var d = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), "value");'
               ' d.set.call(el, vals[k]);'
               ' el.dispatchEvent(new Event("input", { bubbles: true }));'
               ' el.dispatchEvent(new Event("change", { bubbles: true }));'
               ' out.push(k + "=" + String(el.value).slice(0, 22)); });'
               ' return out.join(" ;; "); })()')
    return js(js_code)

def find_work_row_ids():
    """Enumerate mounted work-history input ids (indexes jump after Add/parse)."""
    return js('(function(){ var els = [...document.querySelectorAll("input, textarea")]'
              '.filter(function(e){ return e.id.indexOf("workHistory") >= 0 &&'
              ' e.type !== "hidden" && e.type !== "checkbox" && e.type !== "file"; });'
              ' return JSON.stringify(els.map(function(e){ return e.id; })); })()')

def verify_backnav_committed(needles):
    """On the Candidate Info back-nav review, grep committed body text for the
    values that must be present (needles: list of substrings)."""
    js_code = ('(function(){ var t = document.body.innerText;'
               ' var needles = ' + json.dumps(needles) + ';'
               ' return JSON.stringify(needles.map(function(n){'
               ' return n + "=" + t.includes(n); })); })()')
    return js(js_code)

# Example (the MoneyGram recovery):
#   dump_personal_info()            -> spotted confirmEmail/linkedInURL/zip empty, addr clobbered
#   refill_fields({...})            -> re-set all four
#   verify_backnav_committed(["<email from application_context>", "<street address>",
#                             "DataBank", "givemeajob", "365 Retail Markets"])
