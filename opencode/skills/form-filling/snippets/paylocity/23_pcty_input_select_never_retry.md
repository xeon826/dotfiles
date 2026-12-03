# pcty-input-select (State/country dropdowns) — NEVER-RETRY LEDGER

<employer> req <posting-id> fill, this cycle, agent-browser MCP on fills-Helium.
Widget: `pcty-input-select` (input id `public-site-address-us-state`, wrapper
`...-select-wrapper`, menu `...-dropdown-list-container`, rows `[role=listitem][title="XX"]`).
Symptom: menu opens, rows render, the typed text stays as an UNBOUND display value
(red border + "Select a State/Province" persists; no `[class*="single-value"]` div
appears — that div only renders when a value is actually bound).

## Tried — ALL FAILED to commit a selection (do not retry blind)

1. Trusted Playwright clicks on the input (menu opens or not) and on the option row.
2. Full synthetic pointer sequences (pointerdown→mousedown→pointerup→mouseup→click)
   on the input container, the indicator/chevron, and the option row.
3. React handler invocation — `__reactProps$.onMouseDown` on the input (opens the
   menu reliably) and on the option row (fires; input clears; nothing binds).
4. Keyboard contracts: ArrowDown, **Alt+ArrowDown** (ARIA combobox chord — this one
   reliably OPENS the menu with all 57 rows), typed-filter "f" + ArrowDown + Enter,
   Ctrl+A/Delete clear then single-char typeahead.
5. `scrollIntoView({block:'nearest'})` + trusted row click — needed because option
   rows paint OUTSIDE the clipped fixed menu container (row at y=762 inside a menu
   ending at y=656; elementFromPoint then hits page content — probe before clicking).
6. JS `el.click()` on the leaf/row; duplicate/hidden-DOM checks (none); reload +
   pristine-widget retry (state persists — see gotcha below).

## What worked

**Human handoff.** One manual click on State → Florida committed instantly, and
Josh completed the whole submit by hand. Hand this widget after ≤2 failed recipes
(SKILL §5) — it cost ~15 tool rounds here.

## Gotchas that made it worse

- **Form state persists across reloads** (localStorage): a reload does NOT reset a
  wedged widget — the unbound typed text ("FL") was RESTORED and my fresh "Fl"
  appended to it ("FLFl") so the typeahead filtered on garbage. Clear via the
  widget's own controls, not by reloading.
- The single-value div exists ONLY when bound — use its presence as the bind test:
  `wrap.querySelector('[class*="single-value"]')` text ≠ placeholder.
- Validation downstream lies: "Address is required" at Next Step was caused by the
  unbound state field, not a missing street.
- The one widget that DID commit via react handlers: the masked date input
  (`22_masked_date_react_onchange`). The fiber `props.onChange(option)` commit that
  works on greenhouse react-selects (snippets greenhouse/18) was never directly
  reachable here — the form-level handler lives above a deep emotion-class chain;
  option rows carry only onMouseDown, which fires without binding.

## If you must land this widget again (unproven ideas, next session)

- Walk `__reactFiber$` UP from the row past the menu to the form-level field
  component and call its real `onChange(optionObject)` (greenhouse/20-style store
  dispatch), or
- locate the store Paylocity writes candidate data into and dispatch there.
  Neither attempted — handoff was cheaper. Record the outcome here if tried.
