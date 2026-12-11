# <employer> wd1 talent-pipeline lane (<req-id>, this cycle — parked at review)

Surface: `tools.patchright.*`, real Chrome channel, profile `~/.config/patchright-fills`,
`STEALTH_LAUNCH_ARGS` env patch (workspace MCP entry) verified present at
`~/.npm-global/lib/node_modules/mcp-patchright/dist/browser/manager.js:150` (env-conditional).
Patch state check = grep `STEALTH_PLAYWRIGHT_LAUNCH_ARGS` in that file + workspace
`~/Documents/job-search/.opencode/opencode.jsonc` patchright entry carries the env.

## Tenant map (<employer>.wd1.myworkdayjobs.com/External)

- CXS search: `POST /wday/cxs/<employer>/External/jobs` (works). Detail: **GET**
  `/wday/cxs/<employer>/External/job/<externalPath>` (POST 400s).
- Board → posting → Apply anchor (`adventureButton`, href = `/apply?...`) — trusted click
  reported ok but did NOT navigate; navigate the href directly (real path already walked).
- Entry: "Start Your Application Here!" → Autofill-with-Resume / **Apply Manually** / Use
  My Last Application. Manual = no parse; wizard = 6 steps (authed; 7 pre-auth with
  Create Account as step 1).
- Create-account: dai `email` / `password` / `verifyPassword` + honeypot dai `beecatcher`
  (stay empty). Submit `createAccountSubmitButton`. Password classes: 8+,
  upper/lower/number/special. `bitwarden.generate` special:true may STILL return
  alphanumeric-only — build base+manual specials and verify classes in-call.
- **Post-create landing = transitional "Candidate Home" render; wizard mounts behind it.**
  Vault in the SAME execute as the submit, UNCONDITIONALLY (no landing-state gate).
- Forgot-password round-trip: `forgotPasswordLink` → email + `resetPasswordButton` →
  Thunderbird `subject:"Reset your password"` from `<employer>@otp.workday.com` (~20s) →
  GET link → password+verifyPassword → `resetPasswordButton` → "Password has been reset"
  at `/External/userHome`. Sign-in retry: fetch password via
  `tools.bitwarden.get({object:"password", id})` INSIDE the execute — never rebuild literals.
- Step 1 My Info: how-heard = `#source--source` type "LinkedIn" → filters to NESTED exact
  option → chip proof `[data-automation-id="selectedItem"]` + "1 item selected" text.
  previous-worker radios raw ids. State = BUTTON `#address--countryRegion` (NOT
  regionSubdivision1 — that's County text input). Phone type `#phoneNumber--phoneType`.
  SMS opt-in checkbox dai `phone-sms-opt-in` (re-keys on re-render: kqwx9→kqwxb→kqwxg —
  re-verify unchecked before each Save).
- Step 2 My Experience: 5 Add buttons share `dai=add-button` →
  `:nth-match(button[data-automation-id="add-button"], N)` (1=work 2=edu 3=certs 4=langs
  5=websites). Row ids unpredictable (10→39→74→109→144→187→234→285→340→399). Date
  segments bind via browser_fill ("08"→"8"). Resume upload dai `file-upload-input-ref`
  (browser_file_upload, paths param; chip + "Successfully Uploaded!" + delete-file count).
  Education: year-only (`--firstYearAttended/lastYearAttended`), school catalog LACKS East
  Central College ("No Items.") → row deleted via 11th (last) `button:text-is("Delete")`,
  PDF carries education. `fieldOfStudy` wiped ×2 by re-renders — re-verify all before Save.
  Skills typeahead: zero options mounted (fill + ArrowDown) — left empty, validator passed.
- Step 3 App Questions: work-auth select → Yes mounts REQUIRED conditional
  ("choose the answer...") with 3 options; sponsorship-free = "I am authorized to work
  permanently in the country". Start date MM/DD/YYYY segments. Comp = plain number.
  Conviction screener (3 checkboxes, optional on this tenant) — UNTOUCHED per hard rail.
- Step 4 Voluntary Disclosures: `personalInfoUS--veteranStatus` ("I AM NOT A VETERAN"),
  `--ethnicity` ("I do not wish to answer. (United States of America)"), `--gender` (Male);
  T&C = `termsAndConditions--acceptTermsAndAgreements` (click binds, verify .checked).
- Step 5 Self Identify: CC-305 — 3 disability checkboxes map by y-position (Yes/No/
  "I do not want to answer"); REQUIRES signature `selfIdentifiedDisabilityData--name` +
  `--dateSignedOn` MM/DD/YYYY even when declining.
- Step 6 Review: forward render carries FULL role descriptions (no clamping), attachment
  chip, all answers. Footer morphs to "Submit" (same dai `pageFooterNextButton`).
  Park = verify `.disabled:false`, do not click. `window.__submitCapture` observer armed
  (fetch/XHR POST taps) + server-side `browser_network_requests` — both ready for the
  human submit proof.

## Fill-row helper (proven ×10)

```js
async function addAndFill({ title, company, startM, startY, endM, endY, current, desc }) {
  await tools.patchright.browser_click({ selector: ':nth-match(button[data-automation-id="add-button"], 1)' });
  await tools.patchright.browser_wait_for({ time: 4 });
  const n = await tools.patchright.browser_evaluate({ expression: "(() => Math.max(-1, ...Array.from(document.querySelectorAll('input[id^=\"workExperience-\"]')).map(i => parseInt((i.id.match(/^workExperience-(\\d+)--/) || [])[1] || '-1'))))()" });
  const p = 'workExperience-' + n;
  // fills: --jobTitle, --companyName, --currentlyWorkHere (click), --startDate/endDate-dateSectionMonth/Year-input, --roleDescription
  // verify: read back each via getElementById; checkbox current-flag reads .checked
}
```

## Proven vs failed

**Worked:** browser_fill everywhere (text, textareas, date segments); nth-match Add
clicks; li[role=option] picks; year-only education segments; last-Delete scoping by
y-geometry; one-call resume upload; unconditional vault; forgot-password reset ×2.
**Failed (never retry):** landing-state-gated vault (skipped ×2 — transitional/stale
reads); `:nth-match` NOT supported on agent-browser (this is patchright-only);
`[id="…"]` shorthand `#id` on digit-leading uuids (invalid CSS); reading checkbox state
via `.value`; assuming Apply anchor click navigates (href nav instead); POST to the CXS
detail endpoint.
