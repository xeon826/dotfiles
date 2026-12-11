# Lever deltas — <employer> Financial SE (this cycle, row via orchestrator, parked AT SUBMIT)

Board: jobs.lever.co/<employer>-inc, guest apply. Recipe base: `lever/01`–`05`.

## Survey-reveal mechanism (NEW — first board with a country-gated demographic survey)

- The optional demographic survey ("Demographic Survey for <Company>") renders in
  `div#countrySurvey_all-candidate-locations.section.application-form.hidden` — born
  `display:none`, NO user-facing toggle anywhere in the static HTML (grep the source:
  one section, zero references).
- The reveal control is a separate UNNAMED 251-country `<select>` ("What is your
  location?", class `application-dropdown`) near the Submit button. Selecting the
  country (`el.value = opt.value` + change dispatch) flips the section visible — pure
  CSS-class reveal on server-rendered markup; no re-render.
- **Bindings made while hidden persist and serialize**: survey radios bound via
  `el.click()` while the section was display:none survived the reveal (.checked held,
  0/21 inputs disabled → values POST regardless of visibility). Standard form
  semantics — hidden ≠ disabled.
- Fill order that worked: bind survey values while hidden → select country to reveal →
  park screenshot shows Josh the revealed survey with answers pre-checked. Reveal-first
  is equally fine and more transparent.

## Re-proven (this run)

- Upload-first parse-prefill: staging proof = `resumeStorageId` assigned + byte-exact
  `files[0].size` + chip + Success label (`lever/04`).
- lever/05 parse-prefill deltas ×3 on this board too: name=legal "Joshua", phone raw
  digits, LinkedIn/GitHub bare `http://` no-www, Portfolio EMPTY, website dup'd into
  urls[Other]. Correction pass = MCP `type {clear:true}` binds clean on all five —
  the append bug was patchright-specific, does NOT reproduce on agent-browser MCP.
- Card radios/checkboxes: MCP `check` on `[name="cards[<uuid>][fieldN]"][value="…"]`
  bound 9/11 first-try; 2 off-viewport radios failed Playwright visibility wait —
  in-eval `el.click()` fallback bound both (native inputs, no state gap). Group-level
  checked readback per field is the verification surface.
- Submit anatomy: visible `#btn-submit` ("Submit application", enabled) + hidden
  `hcaptchaSubmitBtn` proxy + 2 hCaptcha iframes + `h-captcha-response` token empty
  until solve = Josh's park step.
- Full-page park screenshot shows the hCaptcha spinner painting OVER the gender radio
  row (capture artifact — DOM readback `genderVisible:true` + `.checked` are truth).
