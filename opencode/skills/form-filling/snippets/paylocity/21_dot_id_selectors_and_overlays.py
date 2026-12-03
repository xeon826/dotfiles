# Paylocity (recruiting.paylocity.com) — selector + overlay recipes
# Proven this cycle <employer> req <posting-id> fill, agent-browser MCP on fills-Helium.
# Surface: agent-browser Code Mode — E = eval helper, C = click, F = fill, U = upload.
#
# TRAP 1 — ids contain DOTS (`info.firstName`, `info.skills`): `#info.firstName`
# is INVALID CSS (parses id="info" + class "skills" -> "Element not found").
# ALWAYS attribute-select: input[id="info.firstName"]
#
# TRAP 2 — OneTrust cookie wrapper id starts with a DIGIT (`0citrus-modal-wrapper`):
# `#0citrus...` is invalid CSS too — use [id="..."]. A leftover div.backdrop inside
# the citrus parent keeps intercepting Playwright clicks even after Accept — remove it.

# cookie banner (usually present on first load)
await C({ selector: "#onetrust-accept-btn-handler" })  # or text-match /accept all/i

# purge overlays before ANY Playwright interaction (backdrop survives Accept)
await E(`(function(){
  let n = 0;
  ['0citrus-modal-wrapper','onetrust-banner-sdk','onetrust-consent-sdk'].forEach(id => {
    document.querySelectorAll('[id="' + id + '"]').forEach(e => { e.remove(); n++; });
  });
  document.querySelectorAll('[class*="backdrop"]').forEach(e => { e.remove(); n++; });
  document.querySelectorAll('.modal-dialog').forEach(e => {
    const t = (e.innerText || '').trim();
    if (!t || t.length < 5) { e.remove(); n++; }   # empty dialog shells
  });
  document.body.classList.remove('modal-open');
  return 'removed ' + n;
})()`)

# hit-test probe — run before diagnosing any "Element not found" / "covered by":
await E(`(function(){
  const el = document.getElementById('info.dateAvailableToStart');
  const r = el.getBoundingClientRect();
  const top = document.elementFromPoint(r.x + r.width/2, r.y + r.height/2);
  return { coveredBy: top === el || el.contains(top) ? null : (top.tagName + '.' + top.className) };
})()`)

# forceUploadResumeModal (auto-opens on Apply page): Escape dismisses it; it can
# re-cover fields later — purge again. Its file input is #btn-forceResume; the
# form's cover-letter input is #btn-coverLetter (in-form, no modal needed).
await P({ key: "Escape" })
await U({ selector: "#btn-coverLetter", files: ["/abs/Cover-Letter-<applicant-surname>.pdf"] })

# Step-1 field ids (req <posting-id> shape): info.firstName/.lastName/.middleName/
# .preferredName/.email/.cellPhone/.phone/.dateAvailableToStart (mask MM/DD/YYYY)/
# .desiredSalaryDescription/.referredBy/.skills(chips)/.smsOptedIn(rw-dropdownlist);
# public-site-address-country/-address-1/-address-2/-city/-county/-us-state/-zip;
# radio name="info.howDidYouHearAboutUs" (values: Online Job Board | Company Website |
# Friend or Family Member | Current Employee | Other); useAttachedResumeToFillOutApplication
# (autofill checkbox — exists only when the upload modal is open).
# Plain text inputs bind fine via fill tool with attribute selectors; radio binds via JS click:
await E(`(function(){ const r = document.querySelector('input[name="info.howDidYouHearAboutUs"][value="Online Job Board"]'); r.click(); return r.checked; })()`)

# Validation probe after clicking Next Step (#btn-submit): scan visible leaf text
await E(`(function(){
  return [...new Set(Array.from(document.querySelectorAll('span, div, p'))
    .filter(e => e.children.length === 0 && e.getClientRects().length &&
      /(required|must be|select a|enter a|provide|invalid)/i.test(e.textContent || ''))
    .map(e => (e.textContent || '').trim().slice(0, 60)))].slice(0, 12);
})()`)
# Submission proof URL: https://recruiting.paylocity.com/Recruiting/Jobs/Success/<reqId>
