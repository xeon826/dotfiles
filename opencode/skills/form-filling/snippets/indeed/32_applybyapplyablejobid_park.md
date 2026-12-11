# Indeed applybyapplyablejobid variant — stale-resume swap + review park (this cycle <employer> <tracker-row> + <employer> <tracker-row>, both parked at review)

Surface: agent-browser MCP on fills-Helium. Indeed-hosted flow (NOT Workday-class) — safe on Helium.

## Entry

- viewjob "Apply with Indeed" is an `<a href>`; trusted/JS clicks can no-op (known anchor trap). Read the anchor's href via eval, navigate the bound tab directly (`open` with `#opencode`). The href carries a FRESH iaUid from the current viewjob render — never reuse an old smartapply URL (iaUid regenerates per entry).

## Flow shape (this variant)

preflight-check ("Complete your application", section cards + "N of M Autofilled" — the count ran 8-of-13 while the real screener total was 13 items; treat the count as informational) → questions/1 (4 address text inputs prefilled from previous responses + 6 single-select radios) → questions/2 (LinkedIn URL text / Desired salary text / SMS-consent radio) → review-module. Contact-info + resume modules AUTO-SKIP when the Indeed profile reads complete — the review's Edit buttons are the only in-flow surface for them.

## Widget notes

- One radio group carried option VALUES "1"/"0" instead of "Yes"/"No" ("Are you 18 years of age or older?") — 1=Yes, 0=No; the review render displays "Yes"/"No" regardless. Map by question text, not value strings.
- SMS consent ("Do you consent to being contacted about this job via text/SMS?") is REQUIRED on this variant with no decline option — standing doctrine (pre-checked = uncheck) implies the No default; answered "0"/No + flagged at review.
- Radios bind via plain `input.click()`; verify by name-group `.checked` scan (all 6 in one eval).
- Text inputs (LinkedIn, salary) bind via prototype setter + input/change; a prefilled Desired Salary carryover sat at 165000 BELOW the posting band floor — verify every prefill against the comp rule.
- Job-alert opt-in checkbox on the review rendered UNCHECKED by default on this variant — verify, no action needed when false.

## Stale-resume detection (contentHash is NOT dispositive)

- `draftData.resumeFiles[0].contentHash` ≠ local sha256 does NOT prove staleness by itself (on-demand renders differ byte-wise — <employer> precedent). The same canonical filename carries across applications (no-prefix rule), so the draft can hold the PREVIOUS application's PDF under the identical name.
- Working signals, in order: (1) resume-selection module "Uploaded N hours ago" label (fresh staging says "Uploaded just now"); (2) render-signature diff between the review's resume text and the local PDF's pdftotext (e.g. hyphenated stacked title renders as-is on the fresh file but joined/stripped on the old parse); (3) fragment-level canary greps (below).

## pdftotext canary trap (2-column resumes)

Phrase-level greps — even space-free normalized — FAIL on column-interleaved or hyphen-wrapped regions of pdftotext output. This run produced 3 false "MISS" verdicts on full-sentence canaries whose every fragment existed in the PDF. Verify with SMALL FRAGMENT greps (`capacity-planning`, `thepause.ai`, section headers) before concluding content drift. Full-sentence space-free canaries that PASS are still valid positive proof.

## Resume swap recipe (review → fresh upload)

1. Review iframe (`iframe[title="Application preview"]`, srcdoc, same-origin): resume Edit = the SECOND `Edit` button (immediately after the `Download` anchor). JS `.click()` works same-origin.
2. Top doc navigates to `resume-selection-module/resume-selection` ("Review your resume" + staged render).
3. "Use a different resume" button — JS `el.click()` by exact textContent (<employer> precedent; MCP ref clicks unreliable on Mosaic buttons). Dialog mounts `input[type=file]` (accept .pdf,.doc,.docx).
4. MCP `upload({selector:'input[type=file]', files:[staged path]})` — dialog shows "Uploading…" then closes; staged render flips to "Uploaded just now" + the fresh render signature.
5. Continue → review-module "Preparing review" → poll for the preview iframe re-mount → re-dump + re-run canaries (§3 parsed-content gate) → verify all answers survived the rebuild.

## Contact module facts (this variant)

- Contact Edit exposes ONLY first/last/phone — **email is the Indeed account email and non-editable in-flow** (<employer> precedent re-proven; fraud-mask note renders under it). Flag at review handoff.
- First-name edit binds via prototype setter and lands on the forward review render.
- Contact Continue → contact-info-module (profile street address, "Not shown to employers") → Update → profile-location pass-through → back to review. These modules verify-and-forward only; no fields need input when the profile is complete.

## No-cover-letter-slot adjudication (×2 evidence)

Review iframe has NO "Supporting documents" section, NO Add buttons, zero "cover letter" text; resume-selection module offers only Tailor-with-AI / Use-a-different-resume / Continue. Letter rides the gmaj companion on the application resume (set_companion) — skip pasting.

## Park state

Submit button ("Submit your application") lives in the TOP document, renders enabled on this variant (invisible reCAPTCHA Enterprise iframes present) — never clicked; park at review-module with the iframe questions render + screenshot as evidence.

## <employer> additions (this cycle, <tracker-row>, parked at review — second lane, same variant)

- **Parallel-lane account-library hazard:** the preflight carryover read "Uploaded 14 minutes ago" with the right canonical filename — it was a SIBLING lane's upload, not a fresh file. Timestamp freshness does NOT prove identity; the render signature (adjacent title + skills order vs the staged PDF's pdftotext) is the dispositive check. Same-file-name cross-lane contamination is now the default assumption on multi-lane nights.
- **Cover-letter slot is variant-variable:** <employer> (above) had NO slot; <employer> HAS one — review iframe "Supporting documents" → Add → navigates to `resume-module/additional-documents` ("Add supporting documents", Write-a-cover-letter radio PRE-CHECKED, textarea 0/4000). Paste via MCP type clear:true; commit proof = value.length exact + head/tail exact + real-newline count (counter readback can concatenate ancestor text nodes — a probe artifact, value checks are dispositive) → Continue → rebuild → letter renders under Supporting documents.
- **Demographic module is 3 pages here:** /1 = Race/Ethnicity combobox (fiber `onMouseUp` open on the combobox div → tag the "Decline to Answer" `[role=option]` → scrollIntoView + elementFromPoint coverage check → trusted tag click; committed = display text swaps + menu collapses) + Gender radios (name="1-3"); /2 = VEVRAA veteran radios (name="3-6"); /3 = CC-305 disability form: Candidate Name e-signature (legal name "<legal-name>" per snippet-31 precedent) + Answered Date text (MM/DD/YYYY committed fine, no format hint in helper) + disability CHECKBOXES name="2-19" (multi-select widget — check exactly ONE, decline option idx 2) + save-prefill/share-with-Indeed consents left unchecked; exit button = "Review your application" (NOT Continue). CC-305 store keys are "2-16"/"2-17" style, not q_hash.
- **Employer questions ran 3 pages:** /1 = 6 radios + 2 required texts (NDA + referral — answer "N/A" when the question supplies that convention); /2 = 8 skill-fit radios (one carried a WRONG autofilled No on "comfortable owning projects independently" — verify every prefill against the bank, <employer> AI-autofill precedent); /3 = 10 open-ended essays as single-line INPUTs (Ashby pattern) — prototype setter + input/change bound all 10 (store-verified exact lengths, err:false); AI-consent radio ("Do you consent to use of Automated Employment Decision Tools?") answered Yes consistent with the standing don't-opt-out posture, flagged at handoff.
- **Stale-resume swap re-run end to end** (review 2nd-Edit → resume-selection → "Use a different resume" JS click → `input[type=file]` MCP upload → "Uploaded just now" + title/skills render flip → Continue → rebuild): recipe re-proven; rebuild shrank preview srcdoc ~655949→654133→657226 (letter added) — preview length deltas are expected per rebuild.
- Job-alert checkbox on review: unchecked by default re-proven; Submit enabled (disabled:false, pe:auto, 2 recaptcha.net Enterprise frames, 0 halt markers) = ready park, never clicked.

## <employer> additions (this cycle, <tracker-row>, parked at review — fourth lane, same variant)

- **Questions set is per-posting variable:** this one ran ONE questions page (5 items: Pronouns text / Current company text / Location city-only / work-auth / sponsorship) — NO questions/2, NO LinkedIn/salary/SMS-consent (<employer> had them), NO essays, NO EEO module, NO attestation page. Enumerate per posting; never assume the previous lane's question set.
- **Carryover can be CORRECT when it matches the clone:** "Current company" prefill "<employer>" looked like a stale prior-response but matched resume 173's present employer exactly — verify carryovers against the CURRENT clone's work history, not against a blanket "carryover = wrong" rule. Wrong-clone carryover still caught by render signature: staged file showed title "SENIOR FULL-STACK SOFTWARE ENGINEER" + TypeScript/React/Redux-first skills ("Uploaded 48 minutes ago", right canonical filename) — sibling lane's clone; swapped end-to-end re-proven (Use-a-different-resume JS click → hidden input upload → "Uploaded just now" + WEB DEVELOPER title + Vue-first skills → Continue → rebuild → signature + answers survived).
- Cover-letter slot PRESENT (<employer> shape): Supporting documents → Add → resume-module/additional-documents, Write-a-cover-letter radio pre-checked, textarea 0/4000. Paste built in Code Mode from per-line awk lengths of the canonical file, paste gated on zero per-line mismatches, MCP type clear:true; commit proof = value.length exact (2108 content + 22 real newlines = 2130), no literal backslash-n, head/tail verbatim. Letter renders under Supporting documents on the rebuilt review; all 4 letter canaries verified on the render (head, psychopath quote, Forleo quote, phone tail).
- Job-alert checkbox unchecked by default (3rd variant in a row); Submit top-doc enabled (disabled:false, pe:auto, no halt markers, 2 recaptcha.net Enterprise iframes) = park. Contact email = account email behind fraud-mask note (re-proven non-editable).

## <employer> additions (this cycle, <tracker-row>, parked at review — third lane, same variant)

- **Cover-letter slot shape #3 — REQUIRED FILE upload on questions/1** ("Please upload your cover letter *", accepts PDF/DOC/DOCX/images/TXT/RTF, hidden `input[type=file]` in-flow). After no-slot (<employer>) and textarea-slot (<employer>). Letter PDF built via LibreOffice MCP (office_create `/data/*.odt` → writer_add_content paragraphs+bullets with blank-paragraph separators → office_convert → cp out), pdftotext -layout verified verbatim, MCP upload on `input[type=file]` → chip "Uploaded just now / Remove"; renders on review under "Questions from the employer" — NO separate Supporting-documents section.
- **Review anatomy this variant: 3 Edits** = contact / resume (sits next to the Download anchor) / questions. Resume Edit click inside the srcdoc iframe navigates the TOP doc to resume-selection — but the SPA transition completes AFTER the eval that clicked returns (URL still reads questions/1/review-module); re-check URL in a follow-up eval before concluding the click failed, never re-click blind.
- **Sibling-lane stale carryover re-caught + swap re-proven end-to-end**: resume-selection read "Uploaded 6 minutes ago" with the right canonical filename but the MASTER render (SENIOR FULL STACK DEVELOPER title + Computer Vision present + no MongoDB) — the <employer> lane's file. Swap: resume Edit → Use-a-different-resume JS click → dialog `input[type=file]` (accept .pdf,.doc,.docx) → MCP upload → "Uploaded just now" + stacked "SENIOR FULL-STACK" title + skills TypeScript-first/MongoDB-8th/PostHog·scikit-learn·Clearbit-tail/no-CV signature → Continue → "Preparing review" rebuild → fresh signature + letter chip + all 10 answers survived. Render signature (title + skills order) stays the dispositive identity check; timestamps prove nothing.
- **This variant's questions/1 carried all 10 employer items on ONE page** (letter, LinkedIn, sponsorship, work-eligibility, remote location, B2B-SaaS fit, how-heard, salary, EST availability, apply-location radio "United States" vs "Kingston, NY") — no questions/2. Salary carryover 135000 replaced with the anchor; verify every prefill re-proven. No skill-fit checkbox grid, no essays, no EEO module, no SMS-consent question on this variant.

## SimX additions (this cycle, <tracker-row>, parked at review — sixth lane, same variant)

- **Questions shape:** 9 single-selects on ONE page — 3 yes/no radios (auth/sponsorship/reside) + 3 experience radios (5 options each) + 2 custom comboboxes (`single-select-question-_r_N_`, options in `Popup-_r_N_` listbox) + **1 FREE-TEXT "Which U.S. state do you currently reside in?" field** that AI-autofill had filled with a TIMEZONE string ("ET- Eastern Time") — honest fix = plain "Florida" via MCP type. No essays, no comp, no how-heard, no EEO module, no attestation page, no letter slot (review iframe zero cover-letter text).
- **Radio off-by-one trap (new, cost one re-entry):** a trusted MCP click on a tagged radio INPUT showed DOM `.checked` on the intended option at scan time, yet the STORE committed the ADJACENT option — caught only on the forward review render. Fix recipe: click the visible LABEL wrapper (`target.closest('label')`, scrollIntoView + elementFromPoint coverage check), then **fiber-store-walk the group (snippet-31 walk) BEFORE Update**; DOM checked alone is not commit proof on this flow. Store walk keyed on `fields["q_<hash>"].value` (hops ~36).
- **"Use a different resume" label morphs:** when the current staged file is already this lane's upload, the button reads **"Upload a different resume"** — match by /a different resume/, not exact text.
- **docx upload identity doctrine:** the review's Download artifact is Indeed's own **PDF CONVERSION** of the docx (`%PDF-1.7`, ~123KB from a 15.8KB docx; content-type application/pdf) — the byte-hash proof (×11 precedent) is structurally inapplicable on docx uploads. Identity = local docx parse (unzip → title sig/employer/skills) + staged render signature (title line + skills order + work-row headers) + render canaries (CDKTF count, CDKTN absence).
- **Clone typo repair loop (proven):** employer-visible typo found in the clone itself (render "CDKTN" matched docx — parse artifact ruled out by exact docx-render agreement). Repair: python zipfile rewrite of `word/document.xml` (backup first), re-verify identity greps, re-stage via the swap path, Continue → rebuild → render canaries (CDKTF ×3, CDKTN absent). Canonical `Canonical-Resume.docx` carries the fix (15839 bytes).
- Resume-swap recipe re-proven ×2 in one lane (carryover swap + typo-fix re-stage); questions answers survive both rebuilds.
- **Draft survives tab death (this cycle re-entry, outcome-a):** fills-Helium parked tab died ~1.5h idle (daemon /json/list all about:blank); fresh viewjob entry (new iaUid) → `/form/preflight-check` card ("Contact information — Section incomplete" label noise, "9 of 9 Autofilled") → Continue-to-resume shows the draft's OWN staged file ("Uploaded just now" label = restored-draft pointer, NOT a fresh upload — judge by render signature, the label lies) → Continue SKIPS questions → review-module with every answer + the typo-fixed docx intact (CDKTF ×3 / CDKTN ×0 canaries). Member-session SmartApply review drafts are SERVER-SIDE per (account, job) pair and survive tab closure + fresh iaUid re-entry. Re-verify on the committed forward render, never on the preflight card labels.
- **gmaj on-demand docx regenerates from stored content:** a local CDKTN→CDKTF fix to a downloaded clone does NOT persist — the next download_resume reproduces the typo from the stored sections. Fix at the source: get_resume → targeted string replace in BOTH `sections[N].items[M].content` AND `sections[N].items[M].structured.description` → full set_resume echo (scoped section_slugs PATCH wipes unlisted sections — <employer>). Verify with a post-set get_resume grep.
- **Canonical-path cross-lane contamination confirmed live:** a sibling lane re-staged the shared `~/Documents/job-search/Canonical-Resume.docx` with its own clone (<employer> title sig); identity greps (title sig + company-absence) caught it before upload. Re-stage from the lane's own resume_id before ANY upload after sibling activity.

## PDF-swap-after-docx-park (this cycle 02:46, same lane — docx→PDF promotion, re-parked)

- Same swap recipe (review Edit → resume-selection → /a different resume/ button → hidden-input MCP upload → "Uploaded just now" → Continue → rebuild). No draft loss, no question re-open, answers survived untouched.
- **Edit-button selector trap:** in-frame `aria-label*='resume'` matches the **"Download resume" anchor FIRST** (fires a preview download to ~/Downloads). Match EXACT `'Edit resume'`.
- **PDF uploads hash-match byte-exact on the review Download artifact** (12th consecutive exact match; 170,728 B, sha256 equal local ↔ in-frame fetch, %PDF magic) — unlike docx uploads, which get converted server-side (hash inapplicable). PDF is the proofable upload format.
- gmaj PDF render drops the "— SimX" title suffix (role-only "SENIOR WEB DEVELOPER" header) — acceptable identity; verify with title + employer + canaries, not the company suffix.
- Indeed renders the staged 1-page PDF as a DENSE parse preview (not the docx-parse layout) — visual difference from the docx park is expected, not drift.

## <employer> additions (this cycle, <tracker-row>, parked at review — seventh lane, zero-questions variant)

- **Question-set variance extends to ZERO:** fresh-iaUid entry landed DIRECTLY at `/form/review-module` — no preflight card stop, no questions pages, no screener/EEO/comp/attestation at all. Review = Contact + Resume + Supporting documents only. Don't hunt for a questions section that doesn't exist; the comp answer ($120K anchor) had no field to land on — report the conflict instead.
- **Sibling carryover caught ×6 by render signature:** "Uploaded 50 minutes ago" + right canonical filename but title "AI SAAS ENGINEER" + React/Next.js front vs this lane's "AI PLATFORM ENGINEER" + LLM/MCP/TS/Node/Express/PostgreSQL front (Express-presence-in-front-six is a fast discriminator). Swap recipe re-proven end-to-end; byte-proof after swap = sha256 exact vs staged file.
- **Letter textarea selector trap on additional-documents:** the page carries TWO textareas — the letter field (class `mosaic-provider-module-apply-resume-*`) and the invisible `g-recaptcha-response`. Bare `textarea` selector is ambiguous → use `textarea[class*="mosaic-provider"]`. Paste proof = value.length exact + newline count exact + counter readback equal (1166/1166/1166 here).
- **In-page hash proof on agent-browser eval (better than download-and-hash):** async IIFE works on the agent-browser MCP eval (unlike patchright, where it serializes as {}) — in-frame `f.contentWindow.fetch(downloadAnchor.href, {credentials:'include'})` → `arrayBuffer` → `crypto.subtle.digest('SHA-256')` → return hex+size+magic. No payload transfer, one call, exact byte proof (159,955 B sha256-equal, %PDF magic).
