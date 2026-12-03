# Workday wd12 (`*.wd12.myworkdayjobs.com`) — submit dispatch + sticky bar + modals

this cycle <employer> fill (<tenant>.wd12, build 2026.48.44). <employer> routes Indeed clicks →
`thirdpartysignin` intercept → own wd12 tenant.

## Submit buttons: onMouseDown, NOT onClick

Workday submit buttons wire through `onMouseDown` (+ form onSubmit); plain JS
`el.click()` no-ops. Dispatch ladder, in order:

1. Trusted element click (agent-browser click tool / CDP input event)
2. JS `el.click()` (works where no isTrusted gate)
3. pointer-events-unmasked trusted click (after clearing the sticky bar)
4. React fiber prop invocation (`__reactProps$` / `__reactEventHandlers$` onMouseDown)
5. Form `onSubmit` invocation directly
6. Humanized mouse journey (move → down → up at coordinates)

## Sticky bar mask

Sticky footer `div.css-19gixl0` masks buttons until `pointer-events:none` is
applied to it — set that before any click near the bottom of the page.

## a11y refs churn in ~7s on wd12

Accessibility snapshot refs go stale in ~7 seconds — snapshot → click must share
ONE execute call. Never snapshot in one tool call and click by ref in the next.

## Modal route buttons live in a CLOSED shadow root

Modal buttons (e.g. route options) are a11y-visible and innerText-visible but
INVISIBLE to `querySelectorAll` and shadow-root walks. **Gotcha:** visibility
filters based on `offsetParent` exclude fixed-position modal buttons — such
filters give false negatives inside Workday modals. Prefer the a11y tree +
coordinate-based click inside the modal.
