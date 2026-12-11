# <employer> wd5 — My Information hydration-crash wedge + patchright field lessons (<tracker-row>, <req-id>, this cycle — parked MID-STEP-2)

Surface: `tools.patchright.*` (real Chrome channel, profile `~/.config/patchright-fills`).
Create-account ARMS on patchright (02 recipe re-proven end-to-end: browser_type
per-char email/password/verify + T&C click + submit → authed session, Candidate Home).

## The wedge (this lane's blocker)

The wizard is 7 steps post-auth: 1 Autofill with Resume → 2 My Information →
3 My Experience → 4-5 Application Questions ×2 → 6 Voluntary Disclosures → 7 Review.
Step 1 upload commits server-side and survives everything ("completed step 1").

My Information (step 2) alternates HYDRATED renders (data-automation-id attributes,
parse prefill, AX refs) with BARE-DOM renders (12 inputs, NO DAIs, no values, unwired)
on a ~10-90s cycle after any mount. Direct-URL entries usually land bare; the first
mount after a full `browser_navigate` is hydrated. NOTHING persists across reloads
until Save-and-Continue succeeds — parse prefill (names/city/phone) exists only in
the first hydrated window and is lost on every reload.

What worked inside a hydrated window (~12s usable after reload):
- AX-ref fills (`browser_fill {ref}`) for all text fields — CSS DAI-selector fills
  hang 20-30s while evaluates see the field (hidden-first-match clone suspected;
  refs resolve the visible tree only). `browser_fill_form` batches by ref.
- CSS click on `input[name="candidateIsPreviousWorker"][value="false"]` (radios bind).
- Continue via `[data-automation-id="pageFooterNextButton"]` → the "Errors Found"
  panel names EVERY missing required field — use the validator as the per-burst
  state oracle instead of DOM readbacks.

Validator-named required fields on this step: First Name, Last Name, Address Line 1,
Postal Code, "How Did You Hear About Us?" (Select-One BUTTON — AX line
`button "Error How Did You Hear About Us?"`; options mount in its aria-controls
listbox as li[role=option]), previous-worker radio.

What failed (never retry blind): CSS DAI fills on this form; ref-clicks on the
My-Info dropdown buttons when refs were >4s old (stale after re-render); promptOption
polling after a failed opener click.

## Account ceremony deltas

- `bitwarden.generate({length})` returns ALPHANUMERIC-ONLY — tenants requiring a
  special char reject it in client validation (field goes [invalid], error names the
  rule). ALWAYS `generate({length, special:true})`. The rejected value LEAKS via AX
  snapshots of [invalid] fields — fill credential fields with browser_type
  `verify:false` and never re-snapshot them mid-ceremony.
- Candidate-portal Settings menu = "Change Email" only (no password change exists).
- `/login` redirects AUTHED sessions to Candidate Home — sign out first for
  forgot-password; the sign-out lives in the account-button menu, which renders late
  on this tenant (poll, don't snapshot once).
- The account password created in-window may be unrecorded if the vault write was
  gated on a later verdict — vault in the SAME execute as the successful submit, and
  if a stale entry exists, flag it (forgot-password via email link is the recovery;
  <employer> 04 recipe).
