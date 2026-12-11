# TrinetHire guest apply (app.trinethire.com) — <employer> <tracker-row>, this cycle submitted

Surface: agent-browser MCP on fills-Helium (headed, PIN_TAB, `--input-mode human`).
First encounter, proven end-to-end incl. submit.

## Topology

- URL shape: `app.trinethire.com/companies/<co-id>-<co-slug>/jobs/<req-id>-<req-slug>`.
- **Dead-req repost pattern:** an old req id renders the FULL JD but the tail states
  "This job is currently not open for applications" (no form, no apply control).
  The company jobs listing (`.../jobs`) links the LIVE (reposted) req under a DIFFERENT
  numeric id — cross-check the listing hrefs before declaring the lane dead.
- Apply = single server-rendered Rails form on the req page. **Guest apply — no account
  creation, no login wall, no email verification.** Plumbing: `authenticity_token`,
  `_method=put`, hidden `job_id`, `type=Job Board`, `applicant[source]=Our Job Board`.
- Submit = plain `input[type=submit]#apply_candidate` ("Submit Application").
  Success proof = URL → `.../jobs/<req>/thank_you` + "Thanks for applying! Your application
  has been successfully submitted". Rails re-renders the form on validation failure and
  never routes to thank_you — the thank_you render is authoritative (form POST also
  visible in the network log; file attachments ride `POST /deepsecure/upload` 200).
  Cloudflare present passively (`/cdn-cgi/challenge-platform` oneshot 200) — never blocked.

## Field map (inventory selectors)

- Contact: `#applicant_first_name`, `#applicant_last_name`, `#applicant_email`,
  `#applicant_address` (placeholder "Address"), `#applicant_city`, `#applicant_state`,
  `#applicant_postal`, `#applicant_phone`, `#applicant_linkedin`
  (placeholder "What is your Linkedin Profile URL?").
- **Honeypot: hidden `input#linkedin` `name="linkedin"`** (label-dup of the real field)
  — leave EMPTY; never confuse with `#applicant_linkedin`.
- Salary: `#applicant_desired_salary` prefills literally "$ 0" — fill a plain number
  (fill cleared it fine); the widget re-renders as "$ 130,000". Per-hour toggle =
  `#applicant_is_per_hour` checkbox, default unchecked (annual).
- Dropdowns (work auth, sponsorship): **jQuery Chosen widgets** — HIDDEN native
  `select.chosen-select` (options `""/true/Yes`, `""/false/No`) + `.chosen-container`
  display. Commit recipe: set the native select value, then
  `dispatchEvent(new Event('change', {bubbles:true}))` (+ jQuery `.trigger('change')` +
  `.trigger('chosen:updated')` when `window.jQuery` exists). Verify BOTH
  `select.value` AND the `#<id>_chosen .chosen-single span` display text.
- Screeners: hidden `answers[<qid>][question_type]` (yes_no | paragraph) +
  `applicant[mandatory]=true` markers; labels render with a literal `*`.
  Native radios `input[name="answers[<qid>][response][]"]` bind via plain `el.click()`.
- Paragraph question = plain `textarea[name="answers[<qid>][response][]"]` — Rails
  server form (no client state), DOM value is what submits; fill tool + exact-length
  readback is sufficient proof (no React store).
- Files: `#applicant_resumes_resume` (Resume) + `#attach_other_files_attach_another_file_1`
  ("Attach another file" generic slot — used for the cover-letter PDF). Direct MCP
  upload on the input; verify `files[0].name/size` + browser-side `crypto.subtle`
  sha256 vs the local file.

## Parallel-lane canonical-filename hazard (re-proven — cost one wrong upload)

Verify-then-upload is NOT atomic. This lane downloaded the clone to the canonical
`Canonical-Resume.pdf`, verified title+hash, and a SIBLING LANE overwrote the file
before the upload ~3 min later — the upload readback size (163904 ≠ 162541 downloaded)
+ pdftotext title check ("SENIOR FULL STACK ENGINEER" vs "AI SOLUTIONS ARCHITECT")
caught it. Fix that held: re-download to a LANE-PRIVATE path
(`/tmp/opencode/<lane>-resume.pdf`), sha256 + render-signature (pdftotext title +
skills-order + zero brackets) verify, re-upload, browser-side sha256 match.
**In parallel-lane sessions ALWAYS stage uploads from a lane-private copy, never the
canonical path; a size/readback mismatch between download and upload = assume overwrite.**

## Fill order that worked

tab_new req URL (+`#opencode`) → tab_switch re-bind → location.href guard →
req-vs-JD verify → full DOM inventory → contact batch fill + readbacks → Chosen
selects → radios → essay (gated draft, exact-length verify) → resume upload
(lane-private, sha256) → letter PDF (LibreOffice html→pdf, key-anchor grep) →
guarded full-form sweep (href + every field + both files + honeypot + submit enabled)
→ full-page screenshot → submit click → thank_you + network POST proof.
