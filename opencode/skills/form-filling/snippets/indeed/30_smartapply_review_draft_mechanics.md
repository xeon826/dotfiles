# SmartApply (smartapply.indeed.com) — review/draft mechanics, proven this cycle (<employer> <tracker-row>, member-session flow)

Entry via Glassdoor Easy Apply on a member session. Companion recipes:
`gd-smartapply/01` (gd_vj token variant), <employer>/4-lane notes in SKILL §Indeed.

## Easy Apply handoff — NEW TAB, slow
Trusted click on the Easy Apply button produces NO visible reaction in the bound tab:
no modal, no navigation, for 2-5 minutes. The flow then opens in a NEW tab
(`agent_browser_tab_list` — look for a fresh `smartapply.indeed.com/.../resume-selection`
tab). Do NOT re-click blindly; poll the tab list, switch binding to the new tab, verify
URL before input.

## Draft state is PER-FLOW-INSTANCE
A fresh Easy Apply entry (new tab) starts a NEW application instance: the OLD draft's
cover letter and question answers do NOT carry into it. What persists:
- resume uploads → Indeed account library (selection screen lists them "Uploaded today")
- contact/location profile data → pre-fills the contact + profile-location modules
What is LOST and must be refilled: question answers AND the cover letter text.
The questions module renders with EMPTY textareas (counters 0/1500) even when a prior
draft had answers — "start with your previous responses" prefill does not populate
them on a fresh instance. Refill every answer from the authoritative record (gmaj
companion / prior review dump), then settle-reverify.

## React textarea writes — settle-reverify is mandatory
Mosaic textareas accept the prototype-setter + InputEvent path, but a write that
verifies at write-time can degrade seconds later (one box decayed to "SSO" — React
state never adopted the DOM value and a later re-render clobbered it). Pattern:
1. fill via setter + InputEvent + change + blur
2. verify write-time length
3. `sleep ~10s`, re-dump ALL boxes (length + head/tail) vs expected
4. re-fill any degraded; repeat until a full clean pass

## Review module = srcdoc iframe
The application preview renders inside a same-origin `<iframe srcdoc>` (~560KB);
`document.body.innerText` shows ONLY chrome/legal — the review looks EMPTY via
innerText and `application-preview` stays length 0. Ground truth:
```js
const f = [...document.querySelectorAll('iframe')].find(f => (f.srcdoc||'').length > 1000);
const t = f.contentDocument.body.innerText;  // 18-20K chars: contact, resume, Q&A, letter
```
Edit buttons (Contact information / Resume / Questions from the employer / Supporting
documents) live in that iframe: `f.contentDocument.querySelectorAll` + el.click()
works (same-origin). Edit navigates the TOP document to the target module; Continue
returns to review-module.

## Submit enablement = invisible reCAPTCHA Enterprise
`[data-testid="submit-application-button"]` renders DISABLED right after the review
appears; recaptcha.net enterprise iframes score the session and the button flips
enabled ~30-60s later with no user action. A disabled Submit at first render is NOT a
validation failure — re-check after a wait. (Park rule unchanged: Submit visible, NOT
clicked.)

## Contact email is NOT editable
The contact-info module shows only first/last/phone inputs; email renders READ-ONLY
("Email <account>@…") with "To reduce fraud, Indeed may hide your contact information
from the employer". No email input exists anywhere in the module — do not hunt for
one; flag at handoff that the account email transmits (attached resume still carries
the preferred address).

## profile-location module
After a contact-module Continue the flow can route through "Add your location"
(`form/profile-location`): country/zip/city-state/street, PRE-FILLED from the profile
— verify values match the address of record, click Update, flow returns to review.

## Flow-position notes
- Modules auto-walk while a draft restores (resume-selection → questions → review can
  cycle without input); judge state by URL + iframe content, not by module order.
- Cover letter re-add: review → Supporting documents "Add" → resume-module →
  "Write a cover letter" radio arrives PRE-CHECKED with an empty textarea (0/4000) →
  paste → verify counter N/4000 equals text length → settle-reverify → Continue.
- Questions module work-auth Yes/No radio carries from the draft (verify `Yes=true`).
