# Rippling 02 — <employer> Strategy (Indeed AOCS link-out variant)

Row 615, parked at review this cycle. fills-Helium, agent-browser MCP.
Proven: full fill + park. Failed paths recorded inline.

## Entry — Indeed AOCS link-out (vs Glassdoor path in 01)

```
viewjob "Apply on company site" anchor (data-testid=viewjob-apply, fresh vjtk)
  -> https://www.indeed.com/onboarding?experienceKey=AOCS_RICH_PROFILE&from=aocs_apply&continue=<thirdpartysignin URL>
  -> IN-TAB redirect lands ats.rippling.com/<co>/jobs/<uuid>   (landing = full JD = liveness proof)
  -> visible "Apply now" BUTTON (role=button, no href) click
  -> /apply?jobBoardSlug=<employer>-strategy&jobId=<uuid>&step=application  (inline SPA, no new tab)
```

## Shape variance vs 01 (<employer>/<employer>)

- HAS required LLM essay: "Share a link to a repo, demo, or short write-up..." —
  single-line text input (`#field-59`), NO N/300 counter. MCP type clear:true binds,
  length + head/tail readback = proof.
- HAS pronouns: DIV[role=combobox] under the Pronouns label. Open = combo.click(),
  options mount in a BODY-LEVEL portal (ancestor walks find nothing).
- HAS comp free-text: `#field-104` "What is your base compensation expectation?"
  — "$115,000" binds raw.
- HAS yes/no radio (sponsorship) + checkbox grids (tools/languages) — native inputs,
  `input.click()` binds, `.checked` readback is truth.
- SMS consent = `input[name=sms_opt_in]` radios (true/false) → click value "false".

## Working sequence

1. **Resume upload**: `input[type=file]` (FIRST match = résumé dropzone) MCP upload.
   Proof = filename chip + "uploaded successfully" + remove button.
   `input.files` reads 0 post-commit — never re-upload on that readback.
2. **Parse verify**: parse fills name/email/phone/location/current-company.
   Current company gets MOST RECENT employer (<employer>) — optional field, verify vs bank.
   Location arrives PARTIAL ("<home-city>") — needs exact-commit (step 4).
3. **Pronouns / yes-no comboboxes**: DIV[role=combobox]; open via combo.click();
   commit via eval-tag (`el.setAttribute('data-agent-tag','x')`) + trusted MCP click
   on `[data-agent-tag=x]`. Verify: committed text in combo + aria-expanded=false.
4. **Location exact-commit**: click opens a suggestion portal with `[role=option]`
   matches typed so far. Type full string (MCP type clear:true) -> portal option
   "<home-city-state-country>" -> tag + trusted click. Typed-string
   match alone is NOT binding proof.
   **Portal traps**: (a) portals mount at body level ONLY while open — scan document-wide
   `[role=option]` with offsetWidth/offsetHeight filter, never ancestor walks;
   (b) options PERSIST in DOM after commit — a bare querySelector scan mid-transition
   shows "still open"; visibility-filtered rescan is the authority;
   (c) two portals can be open at once (leftover location list + newly opened combobox) —
   scope picks per portal, handle the stale one first.
5. **Checkboxes/radios**: one eval, `if (!cb.checked) cb.click()`, read checkedAfter.
6. **Essay**: MCP type into `#field-59`, verify len + head/tail + aria-invalid null.
7. **Cover letter**: second `input[type=file]`. PDF = soffice HTML route
   (`soffice --headless --convert-to pdf`), gate = pdftotext BODY-IN-PDF exact-normalized
   python check. Re-upload REPLACES in place (canonical-basename rename proven safe).
8. **Park**: Apply = sticky floating button, type=submit, disabled:false, in-form.
   NEVER clicked (autosubmit=false). Screenshot `/tmp/opencode/<employer>-parked.png`.

## Failed path (never retry)

- **Class-based selector for 2nd upload**: `label.css-6j1xq9 input[type=file]` worked
  for upload #1, then the post-upload re-render CHURNED the Emotion classes AND both
  labels CONVERGED to `css-o9vbfo` -> "Element not found" on upload #2.
  Working route: tag by position AFTER re-render
  (`querySelectorAll('input[type=file]')[1].setAttribute('data-lane','cover')`)
  -> upload via `input[data-lane='cover']`. Same lesson as 01 ("RE-TAG before each
  upload") with the added edge: CLASS selectors die, data attributes survive.
