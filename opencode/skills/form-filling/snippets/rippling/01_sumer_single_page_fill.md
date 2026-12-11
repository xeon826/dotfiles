# Rippling ATS single-page apply (<employer>, this cycle, <tracker-row> parked — agent-browser fills-Helium)

First Rippling encounter. Surface: agent-browser MCP on fills-Helium (headed, PIN_TAB).
Entry: Glassdoor listing → "Apply on employer site" → GD prefs modal (uncheck
`resumeSourceOptIn` pre-checked opt-in; this variant carried only ONE checkbox, no second
unnamed one) → "Skip for now" → employer careers page (<employer>.com/careers/?jobId=…)
→ apply LINK (`a` whose href = `https://ats.rippling.com/<org>/jobs/<uuid>/apply`) →
navigate in-place with `#opencode`; binding survives (verify eval location.href).

## Form shape (single page, NO review step — park = filled + Apply enabled-unclicked)

- Résumé* dropzone + Cover letter dropzone: TWO identical hidden `input[type=file]`
  (`.doc/.docx/.pdf`), indistinguishable DOM chains — **tag them by position BEFORE
  uploading** (`setAttribute('data-upload','resume'|'coverletter')`), then upload by
  `input[data-upload='…']`. Tags get WIPED by re-renders (verified: wiped between tagging
  and CL upload) — re-check/re-tag immediately before EACH upload.
- Resume parse autofills name/email/location/phone CLEANLY (no parse damage) — upload
  resume FIRST, re-verify parsed fields, then fill the rest.
- Identity/contact text inputs: `#field-N` ids, plain fills via MCP `fill` (clear:true),
  values verify by readback. Phone = country combobox (`#field-34`, prefills "+1 US")
  + digits input (`#field-31`).
- Custom comboboxes (pronouns + EEO): mixed widget types — some are INPUTs
  (`input[role=combobox]`, committed value in `.value`, display textContent stays EMPTY),
  some are DIVs (`div[role=combobox]`, committed value in `.textContent`). Enumerate ALL
  with `document.querySelectorAll('[role=combobox]')` + ancestor-climb question match.
  Click → listbox `[role=option]` mounts with stable `#field-N-list-option-M` ids →
  click option → verify in the RIGHT property (input .value vs div textContent).
- Essays: plain text inputs with `N/300` counters, placeholder-less, `aria="textbox"`.
  Map by ancestor question text (`0/300` suffix marks the field).
- SMS consent: hidden radios `input[name=sms_opt_in]` (value "true"/"false"), NO ids, NO
  labels. Click the styled control: last `div` whose textContent startsWith "No - I do not
  consent" → el.click() binds the hidden radio (verify `.checked`).
- Sticky Apply footer (`div.css-*`, y≈906 h=72) COVERS listbox options rendered near the
  viewport bottom — "covered by div.css-*" click error. Fix: scrollIntoView({block:'center'})
  the option, then click. (Same trap, different element, as GH sticky navbars.)
- hCaptcha marker may sit in HTML with NO widget and NO script loaded (dormant chunk
  reference) — not a wall at fill time; may arm at Submit (Josh's click).

## Verified fill sequence

1. Tag both file inputs → upload resume → wait ~5s → verify chip ("Total 1 file selected"
   + truncated name + remove + "File … uploaded successfully") AND parsed fields.
2. Fill text inputs (contact + essays + LinkedIn required + website) → per-field readback.
3. Pronouns combobox → He/him/his (option-1 of 3+ in list).
4. EEO: Gender (DIV) → Male; race (INPUT) → decline-equivalent option text; Hispanic (DIV)
   → No; Veteran (DIV) → "I am not a protected veteran". ScrollIntoView before each click
   if near viewport bottom.
5. SMS → No (explicit non-consent; radios arrive unchecked, leaving them is NOT the same
   as No on a "Check Yes or No" instruction).
6. Build CL PDF (LibreOffice MCP, /data paths, blank paragraph between blocks) →
   `pdftotext -layout` full-text equality gate (this letter: 2123/2123 chars, quotes
   intact — internal-quote lines are safe when the string doesn't START with a quote) →
   re-tag inputs → upload CL → verify chip renders in the Cover letter section.
7. Final sweep: every field readback + both chips + "File … uploaded successfully" ×2 +
   error scan + full-page screenshot (sticky header paints over mid-page fields in
   fullPage captures — capture artifact, DOM readback is truth).

## Proven / failed

- Proven: positional file-input tagging + re-tag-before-upload; resume parse (clean);
  mixed INPUT/DIV combobox enumeration + option-id clicks; sticky-footer scrollIntoView
  recovery; styled-control click binding hidden SMS radio; LibreOffice CL build + upload.
- Failed/never-retry: trusting `input[type=file]` positional order without tags after a
  re-render; reading `.textContent` on INPUT-role comboboxes for committed values (reads
  empty — value lives in `.value`); clicking bottom listbox options without scrollIntoView.
- No account, no login, no server-side-draft evidence → park keeps the browser alive.

## <employer> deltas (this cycle, <tracker-row> parked at review — second encounter)

- Entry variant: Glassdoor link-out navigated the SAME tab in-place, no careers-page hop:
  listing → prefs modal → "Skip for now" → JV_APPLYPANE pane → pane applyButton →
  ats.rippling.com/en-US/<employer>/jobs/<uuid> job-view → "Apply now" button ×2 →
  in-tab nav to `/apply?jobBoardSlug=<employer>&jobId=<uuid>`.
- GD prefs modal RE-PRE-CHECKS `resumeSourceOptIn` on its SECOND render (pane CTA
  re-triggered it) — verify + uncheck EVERY time, not once.
- Trusted MCP `click` on the GD applyButton silently inert ×2 — JS `el.click()` (atomic
  verify-and-act eval) is the working path on Glassdoor buttons.
- Combobox commits are ASYNC: immediate post-click readback shows the placeholder
  ("Select..." on DIV, "" on INPUT) — the settled re-check a beat later is the authority.
  All four (Gender DIV, race INPUT, Hispanic DIV, Veteran DIV) bound first-try via
  `field-N-list-option-M` id clicks; race decline option text "Choose not to disclose".
- Post-parse résumé `input.files` reads 0 after re-tag — the chip ("Canonical-Resume...pdf ×"
  + "File ... uploaded successfully") is the only staging proof; don't re-upload.
- Shape deltas vs <employer>: NO essays, NO LinkedIn/website fields, NO pronouns, NO salary;
  Location = REQUIRED free-text search-styled input (parse fills it); EEO = Gender / race /
  Hispanic / Veteran only; same hidden-radio SMS pattern.
- LibreOffice convert: `office_convert_document` takes explicit `output_file` (no `format`).
- Cover-letter equality gate: pdftotext -layout renders mid-word line wraps as
  "multi- worker" (hyphen at line end) — join `-\s+` → `-` before comparing; 1490/1490.
