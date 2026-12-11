# Ashby autofill-dropzone fill (<employer>, this cycle, <tracker-row> parked at review)

Surface: agent-browser MCP on fills-Helium (headed, PIN_TAB). Entry: Glassdoor listing
→ "Apply on employer site" → employer careers page → Ashby standalone URL.

## Glassdoor pre-redirect prefs modal (apply-on-employer-site variant)

Click on "Apply on employer site" opens a Glassdoor interstitial BEFORE any tab opens:
"You're all set to apply – take a moment to set yourself up for an easier search".
It carries **PRE-CHECKED opt-ins**: `input[name=resumeSourceOptIn]` ("Allow employers to
find me through Indeed using my Glassdoor resume and profile") + one unnamed checkbox.
Recipe: uncheck both (consent rails — site pre-checked = agent unchecks), then click
"Skip for now" (NOT "Update"). Employer-site tab then opens (poll `tab list`; the GD
listing tab side-navigates to a search page — expected, same as greenhouse/25).

## Entry URL

Careers page (<employer-domain>/careers/<slug>) embeds Ashby in an iframe
(`jobs.ashbyhq.com/<co>/<uuid>/application?embed=js&displayMode=application-form-only`).
Pull the iframe src via eval, strip the embed params, open standalone with `#opencode`.

## Fill sequence (all verified on <employer> board)

1. Text fields (7): prototype-setter + input/change/blur events, fill by `#id`
   (`_systemfield_name`, `_systemfield_email`, `phone_number`,
   `question_<id>` city/LinkedIn/how-heard/website/anything-else). Readback verified.
2. Yes/No gates: aria-pressed BUTTON pairs — trusted MCP `click @ref` (JS el.click()
   ignored). Verify `aria-pressed` across ALL buttons; hidden backing checkbox
   (`question_<id>`) checks on **Yes only** — No leaving it unchecked is the CORRECT
   bound state.
3. EEO radios: trusted clicks by fresh snapshot refs; verify `.checked` per group
   (3 gender / 8 race / 3 veteran, Decline options = last of each).
4. Resume: upload to the **autofill dropzone** (`input[type=file]:not([id])`, labeled
   "Upload your resume here to autofill") — green "Autofill completed" banner + name/email
   parse + file chip + Replace button confirm.
5. Cover letter: <employer> has BOTH file slots — upload the LibreOffice-built PDF to
   `input#cover_letter`.

## Traps (this board)

- **Autofill parse OVERWRITES manually-filled text fields at upload time**: LinkedIn was
  setter-filled `https://www.linkedin.com/in/…` and the dropzone parse rewrote it to the
  resume's literal bare form. Order fix: upload resume FIRST, then fill/verify text
  fields (or re-verify every field after the upload). Bare form matched dispatch identity
  + resume verbatim; field `type=text` → no URL validation; aria-invalid stayed 0.
- **`_systemfield_resume.files.length` reads 0 PERMANENTLY** on this variant even after
  settle — the file lives in dropzone state, the input readback is a permanent lie.
  Filename chip + Replace button = the ONLY staging proof (do not re-upload; double-
  attachment risk).
- Light form: NO salary, NO years gates, NO essays, NO ALAN, NO location typeahead
  (city+state is plain text). Park = filled form + Submit enabled-unclicked; visible
  reCAPTCHA badge at Submit; **NO server-side draft — park keeps the browser alive.**
- Board variance per req (this cycle <posting-title> re-fill, <tracker-row>): same form
  shape ADDS a required single-line "Are you currently leveled as Senior-level or
  higher at your latest company?" text question ("Yes") and how-heard renders as a
  7-option RADIO grid (not text) — enumerate the question set per req, don't assume
  yesterday's shape. Everything else in this recipe held verbatim; full re-fill ~6 min.

## Cover-letter PDF build (LibreOffice MCP) — quote-delimiter gotcha

`office_create_document /data/<name>.odt` (container paths ONLY — `~` resolves to the
container home and errors) → `writer_add_content` blocks (empty-string paragraph = blank
line between blocks) → `office_convert_document` → `.pdf`. **Trap: a JS string literal
beginning with `"` loses that quote to the string delimiter** (`"Write code…"` became
`Write code…`); escape it (`\"…`). Gate: `pdftotext -layout` + normalized diff vs the
source letter — similarity < 1.0 or any missing line = rebuild (caught exactly this
1-char loss at 0.9998 before upload).

## Proven / failed

- Proven: setter fills ×7, trusted toggle clicks ×2, trusted radio clicks ×3, dropzone
  upload → required-field propagation (async, chip+Replace proof), CL upload by id,
  standalone-URL pivot from iframe src, snapshot-ref mapping in DOM order.
- Failed/never-retry: filling text fields BEFORE the resume upload without re-verify
  (autofill overwrite); trusting `input.files` on the propagated resume field.
