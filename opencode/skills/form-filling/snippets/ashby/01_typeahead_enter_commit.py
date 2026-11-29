# Ashby typeahead — exact-commit recipe (SentiLink #181, 2026-11-29).
#
# TRAP (hit live, cost one wrong commit): typing auto-highlights the FIRST
# option (aria-selected=true). ArrowDown ADVANCES off it and Enter then
# commits option 2 — typed "St. Petersburg, Florida, United States", got
# "Saint Petersburg, Pennsylvania, United States". A trusted coordinate
# click on the option rect did NOT commit at all either.
#
# WORKING PATH: setter-type the FULL exact string (collapses the list to
# the one match), verify the first option has aria-selected="true",
# then press Enter ONLY. Committed state = input.value equals the exact
# string. A red border on a filled field can be focus styling — blur
# another field and re-screenshot before diagnosing.

import json, time

LOCATION = "St. Petersburg, Florida, United States"

js("""
(() => {
  const el = document.querySelector('input[placeholder*="Start typing"]');
  if (!el) return 'MISSING';
  el.scrollIntoView({block: 'center'});
  el.focus();
  const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  setter.call(el, '');
  el.dispatchEvent(new Event('input', {bubbles: true}));
  setter.call(el, '""" + LOCATION + """');
  el.dispatchEvent(new Event('input', {bubbles: true}));
  return 'typed:' + el.value;
})()
""")
time.sleep(3)

pre = js("""
(() => {
  const first = document.querySelector('[role="option"], [role="listbox"] li');
  return JSON.stringify({
    firstText: first ? (first.innerText || '').trim().slice(0, 60) : null,
    selected: first ? first.getAttribute('aria-selected') : null,
  });
})()
""")
print("pre:", pre)  # require firstText == LOCATION and selected == 'true'

# Enter ONLY — no ArrowDown
js("document.activeElement.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', bubbles: true})); return 'enter'")
time.sleep(1.5)

v = js("""
(() => {
  const el = document.querySelector('input[placeholder*="Start typing"]');
  return JSON.stringify({committed: el ? el.value : null});
})()
""")
print("verify:", v)  # require committed == LOCATION
