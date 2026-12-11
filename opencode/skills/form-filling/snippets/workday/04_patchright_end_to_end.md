# <employer> wd1 end-to-end on patchright (<tracker-row>, <req-id>, this cycle — parked at review)

Full agent-side run: account recovery → sign-in → 5-step wizard → Review, Submit untouched.
Surface: `tools.patchright.*` (workspace "patchright" entry, real Chrome channel, profile
`~/.config/patchright-fills`, headed). See `02_wd1_input_attestation_create_account.md`
for why this surface (input attestation arms on Patchright).

## Patchright tool-surface facts (this build)

- **`browser_run_code_unsafe` result channel is BROKEN** — its MCP result fails schema
  validation (content[0].text undefined) regardless of script return shape. Use
  `browser_evaluate` for ALL page reads.
- **`browser_evaluate` expressions MUST return a value.** An expression returning
  `undefined` (e.g. bare `querySelectorAll(...).forEach(removeAttribute)`) crashes the
  MCP result envelope with the same -32602 shape. Wrap cleanups as IIFEs returning a count.
- **`browser_evaluate` returns PARSED objects** — do NOT `JSON.parse(typeof x === "string" ? x : "{}")`;
  that ternary silently collapses object results to `{}` (cost one lost checkbox click here).
- **`browser_fill` = single-field `{selector, text}`** (Playwright fill semantics: REPLACES
  value + fires input events). The `fields[]` batch signature in the search index belongs to
  `browser_fill_form`. Proven the reliable clear-then-type on wd inputs.
- **`browser_press_key({selector})` does NOT focus the element**: editing keys
  (Control+a, Backspace) are dead — native editing needs real focus. Event-handler keys
  (ArrowDown) DO deliver (listeners fire unfocused). Clearing = `browser_fill` (replace)
  or JS `el.focus(); el.select();` + `browser_type` (per-char typing replaces the selection).
- `browser_file_upload` = setInputFiles semantics: a second single-path call REPLACES the
  FileList — multi-file staging must pass ALL paths in ONE call.
- **`browser_wait_for({time})` does NOT sleep on the Code Mode bridge** (returns in seconds regardless of the ms value — <tenant> outage-poll incident this cycle): real waits go through a shell `sleep`/poll loop.
- `browser_network_requests({})` caps at 500 entries; count-diff is meaningless once
  saturated — landing state is the verdict channel.

## Account ceremony (stale-vault-credential recovery, fully agent-side)

Vault entry existed (`<employer> Workday (<employer>.wd1.myworkdayjobs.com)`) but its password
failed sign-in ("wrong email/password or account locked"). Working path:
1. Login page → `forgotPasswordLink` → panel swaps to email + `resetPasswordButton`.
2. Submit → "You will receive an email … if an account exists" (ambiguous by design).
3. Thunderbird `searchMessages({query:"subject:Reset your password for your candidate account"})`
   — arrives in ~20s from amazonses.com; body carries a
   `…/Careers/passwordreset/<token>/?redirect=…&username=…` link (2h expiry).
4. Navigate the link → password+verifyPassword form → `browser_fill` both →
   `resetPasswordButton` → lands on login with "Password has been reset" banner.
5. Sign in with the new password (`email`+`password`+`signInSubmitButton`) → authed,
   redirected straight into the apply wizard.
6. `bitwarden.edit_item({id, login:{password}, notes})` — schema-verified safe for secrets.
Note: create-account on an EXISTING email bounces to `login?redirect=…` with no error
(<employer> attempt-2 signature). Alert/toast text is a noisy channel — the "successfully
deleted" toast for the cover letter appeared mid-flow while the server actually retained
both files (final Review showed both banners). Review render = attachment authority.

## Wizard shape (<employer> wd1, authed)

`https://<employer>.wd1.myworkdayjobs.com/Careers/job/<path>/apply` — **5 steps**: My Information →
My Experience → Application Questions → Voluntary Disclosures → Review. NO autofill-resume
step, NO resume parse (work history starts EMPTY — build rows by hand), NO
years-of-experience question, NO start-date question, NO disability/pronoun widgets.
Step transitions lag several seconds: the post-click readback repeatedly catches the OLD
render with the old stepper — re-read in a fresh call before concluding failure.
SPA transition lag applies to `wait_for` too (pageFooterNextButton is always visible).

## Step 1 My Information

Account-profile prefill (not resume parse): legal/preferred name, address, phone all
correct out of the box. Verify values; answer previous-worker radio `candidateIsPreviousWorker`
(`false` = No). How-heard defaults Glassdoor.com on this entry path.

## Step 2 My Experience (the heavy step)

- Work rows: `Add` / `Add Another` = `button[data-automation-id="add-button"]` (first in
  DOM order = work section; second = education). New rows mount with UNPREDICTABLE ids
  (26 → 55 → 86 → 121 → 160 → 203 → 250 → 301 → 356 → 415) — re-scan
  `input[id^="workExperience-"]` for max id per row; never assume sequential.
- Row fields: `--jobTitle`, `--companyName`, `--location` (optional), `--currentlyWorkHere`
  checkbox (hides endDate when checked), `--startDate/endDate-dateSectionMonth-input` +
  `…Year-input`, `--roleDescription` textarea.
- **Segmented MM/YYYY dates bind via `browser_fill` directly** ("08" normalizes to stored
  "8"; visible label pads to "08"). No pointer dance needed on this tenant.
- Row re-render mid-fill re-indexed ids ONCE (transient null readback) then re-stabilized
  — re-inventory after any checkbox toggle.
- **`education-5--fieldOfStudy` value WIPED TWICE by re-renders** (school + degree
  survived; field didn't). Re-verify ALL step-2 values immediately before Save.
- Degree dropdown: wrapper `div[data-automation-id="formField-degree"]` → real control is
  the inner **BUTTON** `#education-<n>--degree`. Options mount as `div[data-automation-id="promptOption"]`
  (workday listbox). Degree catalog: Other / HS / Associate's / Bachelor's / Master's /
  Doctorate×4 / RN — no coursework option (no-false-degree doctrine: one degree row only).
- Skills typeahead (`input#skills--skills`): ArrowDown mounts `activeListContainer` with
  promptOption rows; **the suggestion list NEVER re-filters** — after the first query it
  is stuck on stale options (not the hydration-crash bare-DOM wedge: clicks/expand work,
  updates don't). Practical cap: ONE skill chip (exact-match pick from the first mount).
  Section is optional — accept 1 chip, let the attached PDF carry the rest. Do not burn
  calls on re-filter attempts (fill / JS-select+retype / remount all stale).
- Upload widget: hidden `input[data-automation-id="file-upload-input-ref"]`, `multiple=true`,
  accept="". Stage resume+cover-letter PDFs in ONE browser_file_upload call. Chip proof =
  filename + KB size + "Successfully Uploaded!". **Double-fire duplicate chips** happen —
  count `button[data-automation-id="delete-file"]` aria-labels; delete extras via a scoped
  walk up from the duplicate filename TEXT node to the nearest delete button.
- LinkedIn: `input#socialNetworkAccounts--linkedInAccount`.

## Step 3 Application Questions (primaryQuestionnaire--<hash>)

Six Select One + one salary textarea:
- Question dropdown buttons carry stable `id="primaryQuestionnaire--<hash>"` — target by
  id, never by index (committing one question changes the Select-One-only button list).
- Options mount as **`li[role="option"]`** inside the button's `aria-controls` listbox
  (NOT promptOption — different widget family from step 2). Scope by aria-controls id.
- Already-open dropdown: clicking the button again parity-toggles it CLOSED (pick from
  the open list without re-clicking).
- Salary = free textarea → plain number ("170000").
- Match rules: `/^yes/i`, `/^no/i` fine for Yes/No selects; **prefix matching bites on
  multi-word options** — "Email" prefix-matched "Email & SMS" (SMS-consent enrollment!).
  Always dump options and prefer EXACT text ("Email"), or enumerate-and-pick.
- This tenant's questions: sponsorship (No), US work-auth (Yes), relocate (No), interview
  language (English), scheduling-contact method (Email), desired base salary (170000),
  contract-roles interest (No).

## Step 4 Voluntary Disclosures

- `personalInfoUS--ethnicity` / `--gender` / `--veteranStatus` dropdowns (li[role=option]
  family, same recipe). Ethnicity decline wording = "Not Specified (United States of
  America)"; gender = Male; veteran = "I am not a veteran".
- NO separate Hispanic question (folded into ethnicity catalog), no disability/pronouns.
- Required attestation: `input#termsAndConditions--acceptTermsAndAgreements` (accuracy
  certification) — click binds, verify `.checked`.

## Step 5 Review (PARK STATE)

- Forward render carries FULL role descriptions (no clamping on this tenant), document
  banners with KB sizes, every screener + EEO answer in display form.
- Footer button morphs `Save and Continue` → `Submit` (same dai `pageFooterNextButton`) —
  identify by TEXT before any click. Park = do not touch.
- Location fields left empty render "No Response" (intentional — resume has no per-job
  locations); optional-field wipes also render as "No Response".

## Proven vs failed (patchright + <employer> wd1)

**Worked:** browser_fill everywhere (text, textareas, date segments); click+per-char
press_key digits for date fallback; li[role=option] picks scoped by aria-controls;
promptOption picks for step-2 menus; one-call multi-file upload; duplicate-chip scoped
delete; forgot-password reset end-to-end.
**Failed (never retry):** browser_run_code_unsafe (broken result channel); undefined-return
browser_evaluate expressions; press_key as focus+edit tool (Control+a/Backspace dead);
JSON.parse-with-string-ternary on evaluate returns; skills typeahead re-filter (stale-list
wedge, 4 mechanisms tried); browser_type for clear-then-type (appends/inserts at caret-0
without selection); tag attributes without per-call cleanup (strict-mode double-match).
