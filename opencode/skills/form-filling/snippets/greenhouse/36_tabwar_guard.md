# greenhouse/36 — <employer> board: guard-on-write tab war, fiber route 7th board, race ×7

Row 689 <employer> Principal SWE AI Infra — GH jid **<posting-id>** via boards-api
(`GET /v1/boards/<employer>/jobs`, doubles as liveness proof), this cycle, fills-Helium,
parked at review. Form renders INLINE on the posting page (`form#application-form`,
no embed pivot needed).

## TAB WAR: guard-on-write is the ONLY protection (incident)

Sibling lane (<employer> Ventures) shared the fills daemon; the bound-tab pointer drifted
BETWEEN calls twice (tab-index churn on sibling open/close — PIN_TAB did not hold):
1. **First drift = 5 silent wrong-tab writes**: text types (first/last/preferred/email/
   phone) landed in the SIBLING's form. Detect = the readback eval's origin echoed
   `embed/job_app?token=…&for=irgventuresllc`. Values were canonical Josh identity
   (identical to what that lane fills) — benign, flagged to orchestrator.
2. **Second drift = GUARD-FAIL, 0 writes** — the atomic in-eval guard worked.

Standing rules:
- `tab_switch` immediately before a call does NOT prevent drift (window is cross-call);
  **every write batch must carry the guard INSIDE the eval**: `if (!location.href.includes('<board-token-slug>')) return 'GUARD-FAIL:'+location.href;`
- Readback/verification evals echo origin — check it on EVERY response, not just writes.
- MCP `type`/`click`/`upload` by selector CANNOT distinguish boards (both forms have
  `#resume`, `#phone`) — a drifted upload/letter is indistinguishable from success
  without a chip/length readback ON YOUR tab. Prefer atomic in-eval writes (setter +
  input/change) for ALL text; reserve MCP upload for files (identical canonical PDF
  makes drift benign), and do the letter as ONE guarded eval (click "Enter manually"
  with full mouse sequence → in-page await `#cover_letter_text` mount → b64 setter →
  length/anchor verify — zero drift window).

## Board shape (remix-css classic inline)

- Fiber `selectOption` route (RE-WALK4) re-proven 11/11 first-try from STATIC
  `props.options`: country (244 dial codes, "United States +1" renders "+1"),
  residence (196), state (62), 5 Yes/No questions, gender/hispanic/veteran.
- Field set: first/last/preferred/email, `#country` dial codes, ITI phone (raw digits
  → "<phone-formatted>"; verify `.iti__selected-country` aria-label post-init),
  `#resume` + `#cover_letter` files + "Enter manually" (`data-testid="cover_letter-text"`),
  residence country + State selects, LinkedIn-URL text, employed-before / currently /
  authorized / sponsorship / privacy-consent Yes-No selects, gender/hispanic/veteran.
- **NO comp, NO how-heard, NO years, NO essays** — comp anchor has no landing spot
  (866/867 precedent ×3).
- **race late-mount ×7**: "Please identify your race*" (aria-required=true) absent in
  pre-fill inventory, mounts after gender+hispanic commits; left blank per EEO-blank
  rule + dispatch; coupling loop did NOT fire this lane (trio committed straight to
  stable end-state — 33 rewalk precedent).
- **`grecaptcha-error` = error-scan noise**: badge-only boards carry this EMPTY div
  (visible, class matches `[class*=error]`) — whitelist it before counting errors;
  real field errors show text + aria-invalid.
- JD body may carry stale boilerplate ("this application is not available for this
  position") while boards-api + form are live — JD prose is not a liveness signal.
- No server draft → park keeps the tab alive; Submit enabled/pe:auto/no-halt at park.

## Letter paste numbers

1846 chars (HTML→text: `</p>`→blank line, `<br>`→LF, strip, unescape, ASCII-only),
word-stream == `pdftotext` of the gmaj companion PDF (identity gate, host-side).
sha256 of the text recorded in the fill report for the paste proof.
