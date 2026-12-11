# Dayforce phone compact-widget fix (YA Group 784, this cycle)

Failure: submit POST `/api/geo/yagroup/JobApplication/jobpostingapplication` -> HTTP 400,
banner "Your application wasn't submitted. Try again later." + detail
`REQUIRED_FIELD Section:'Personal Information' Field:'MobilePhone'` (+ `MobilePhoneCountryCode`).
First attempt showed ONLY the generic "Try again later" text; the field detail appeared on a
later attempt. Cause: the phone input was visibly EMPTY on the Candidate Info step (the lane's
readback had verified a value that a later step transition wiped, or the fill never committed).

Markup: AntD Space.Compact group —
- country: `.ant-select` `[test-id="personal-info-mobile-phone-dropdown"]` (searchable combobox)
- number: `input#jobPostingApplication_personalInfo_mobilePhone` (`test-id="personal-info-mobile-phone-text-input"`, aria-required)
- hidden model field: `input#jobPostingApplication_personalInfo_mobilePhoneCountryCode`

Working fix (raw CDP Runtime.evaluate, suppress_origin=True):

```js
// 1. open the dropdown (mousedown on selector)
document.querySelector('[test-id="personal-info-mobile-phone-dropdown"] .ant-select-selector')
  .dispatchEvent(new MouseEvent('mousedown', {bubbles: true}));
// 2. pick the option (listbox renders in portal)
const us = [...document.querySelectorAll('.ant-select-item-option')]
  .find(o => /united states/i.test(o.textContent) && o.offsetParent);
us.dispatchEvent(new MouseEvent('mousedown', {bubbles: true}));
us.dispatchEvent(new MouseEvent('mouseup', {bubbles: true}));
us.click();
// 3. fill the number (native setter + input event)
const inp = document.getElementById('jobPostingApplication_personalInfo_mobilePhone');
const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
inp.focus(); setter.call(inp, '<phone-dashed>');
inp.dispatchEvent(new Event('input', {bubbles: true}));
inp.dispatchEvent(new Event('change', {bubbles: true}));
```

Readback MUST include the HIDDEN field, not just the visible input:
`{phone: inp.value, ccHidden: ccInput.value /* "US" */, ccDisplay: ".ant-select-selection-item" text /* "🇺🇸 +1" */}`.

Meta-lessons:
1. Before parking at Submit, re-verify ALL candidate-info inputs INCLUDING hidden model fields
   (`input[id*="CountryCode"]`, etc.) — visible-value readback at fill time does not survive
   step transitions on this portal.
2. Dayforce's generic "Try again later" banner can mask field-level validation; click Submit
   once more and read the detailed `REQUIRED_FIELD Section/Field` banner before assuming a
   server outage. Network capture (`Network.enable` on the page target) proves the 400.
3. SPA step nav (step buttons / Next) preserves answers — page reload does NOT (guest apply,
   no server draft).
