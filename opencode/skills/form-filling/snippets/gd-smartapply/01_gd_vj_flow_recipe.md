# Glassdoor Easy Apply → Indeed SmartApply (gd_vj variant) — agent-browser MCP recipe

Proven this cycle/02 <employer> fill (<tracker-row>), fills-Helium (mcp-fills wrapper, port 9223).
The Glassdoor-hosted gd_vj smartapply is a DISTINCT variant from both the Indeed-viewjob
smartapply and the beta/applybyapplyablejobid flows — token-carried, no Indeed login wall.

## Flow signature

- Entry: Glassdoor job-listing page → click **Easy Apply** button. The click shows NO modal
  and NO navigation in the bound tab — **it opens a NEW TAB** at
  `smartapply.indeed.com/beta/indeedapply/form/resume-selection-module/resume-selection`
  (applystart `from=gd_vj` token fired from the listing page). After the click:
  `tab list` FIRST, `tab_switch` to the new tab, in-eval `location.href` verify.
  (MCP typed tool: `tab_switch({tab: "t4"})` — key is `tab`, NOT `tabId`.)
- No login ceremony anywhere: the gd_vj token carries the session; Glassdoor itself never
  needs to be signed in for the apply to work. Bitwarden never touched.
- Module order seen: resume-selection → questions → demographic-questions → review.

## Resume-selection module (stale-file trap)

- Radio options include the Indeed profile resumes AND stale FILE-only resumes from
  PREVIOUS applications (seen: `<employer>-Resume.pdf`). Never select a stale one.
- Swap path: **upload tool directly on the hidden `input[type=file]` CSS selector**
  (MCP `upload({selector:'input[type=file]', files:[...]})`) — the upload call itself
  binds the intercepted chooser in one step. Do NOT act-click **"Upload a different
  file"** first: that click opens the NATIVE OS file dialog on Josh's desktop (outside
  the page DOM, undrivable by CDP) and blocks the input until a human resolves it.
- Staging proof: the stale filename in the radio list REPLACES in-place with the new
  filename; select that radio; verify `input.checked === true` + label carries
  "<filename> Uploaded just now". Then Continue.
- `_initialData.savedFile` stays `null` at module entry on this variant — the radio label
  is the staging proof; the definitive hash check happens at review (below).

## Screener + EEO modules

- Screener questions may arrive PREFILLED from previous responses ("To save time, we may
  start with your previous responses") — verify each against the answer bank, don't refill.
- EEO: veteran + gender native radio groups (`.checked` readback verifies) + Race/Ethnicity
  **Mosaic dialog combobox** (`[role=combobox][aria-haspopup=dialog]`): dispatch
  mousedown→mouseup→click on the div to open, options mount as `[role=option]`, pick by
  exact text with the same event sequence; committed = combobox div textContent changed +
  `aria-expanded=false`. (Re-verified <employer> pattern.)
- Module exits work via plain trusted `@ref` clicks (no pointer-sequence needed on gd_vj).

## Review module (iframe-wrapped)

- The page is a MINIMAL SHELL (~700 chars in `main`) — **all review content lives inside
  `iframe[title*=Application]`**; read `frame.contentDocument.body.innerText` (same-origin,
  accessible). The a11y snapshot after full render DOES surface iframe content as refs.
- Contact data arrives from the Indeed profile (`formFields.*.provider = JOB_SEEKER_PROFILE_DATA`):
  email = the Indeed ACCOUNT email (may differ from the application answer bank), city =
  profile city. Both surface as review flags for Josh (Edit contact information link exists).
- **Supporting documents → "Add supporting documents"** = cover-letter slot on this variant
  (earlier SmartApply precedents had none): "Write a cover letter" radio arrives PRE-CHECKED,
  plain textarea (no file input). Paste text, verify `ta.value.length === letter.length`
  EXACTLY (<employer> append-trap rule; box starts empty so one type is safe), Continue
  commits it to the review render ("Supporting documents / Cover letter / <text>").

## Byte-identity proof (the definitive resume check)

- The review iframe's **Download** link (`apply-preview.indeed.com/...attachment?apiToken=...`)
  returns **0 bytes via curl** (session-bound). Proven path: IN-FRAME
  `fetch(a.href, {credentials:'include'})` → `arrayBuffer()` → `crypto.subtle.digest('SHA-256')`
  → hex; compare against `sha256sum` of the local staged PDF. Match (bytes + hash) = the
  file going out is the staged copy. (156,733 B match proven on <employer>.)

## Submit gate

- "Submit your application" is DISABLED until the visible reCAPTCHA v2 checkbox (recaptcha.net
  enterprise anchor, 256×60, near the submit button) is checked — captcha = human handoff
  per SKILL §5. Two anchor iframes may exist (one per earlier module) — irrelevant, both dead
  to agents; the human checks the visible one.

## Vanished-review triage (this cycle follow-up)

A parked gd_vj review tab can disappear because **Submit already happened** (submit navigates the tab away). Fresh Easy Apply entry then answers **"You've already applied to this job"** (applybyapplyablejobid URL, iaUid regenerated) — that gate means a submitted application RECORD exists; do NOT try to re-stage through it. System of record: `myjobs.indeed.com/applied` — gd_vj-sourced submissions show "Applied today on Glassdoor" per job. Check there BEFORE any re-fill; a post-submit dashboard tab (`u.indeed.com/o/dashboard?workflowExecutionId=…`) may also be sitting in the tab list. Tab indices renumber across lanes — match by URL pattern (smartapply/glassdoor/indeed dashboard), never by remembered index.

## this cycle <employer> deltas (<tracker-row>, third gd_vj run — recipe held, corrections)

- **`applybyapplyablejobid` URL is also the FRESH-ENTRY form.** The Easy Apply click opened
  that variant and transitioned client-side to resume-selection — no gate. The vanished-review
  triage's "applybyapplyablejobid = already applied" association is not the signal; the PAGE
  content decides.
- **Mid-flow module regression (render race):** the wizard re-entered resume-selection (29%)
  with no user action. The staged upload SURVIVED; the questions-module answers were LOST
  (fresh draft state — LinkedIn reverted to the 42-char profile prefill, essays empty; the
  sponsorship prefill persisted). Answers commit ONLY at the module's Continue. Name hashes
  (`q_…`) stayed stable across re-mounts. On any re-entry at questions: re-verify all four
  fields, refill, advance in ONE clean Continue pass.
- **Race/Ethnicity combobox on this flow:** `[role=option]` nodes render 0×0 (invisible a11y
  mirrors; `elementFromPoint` hits `nav.gnav`) → the dispatched mousedown/mouseup/click pick
  no-ops AND the trusted MCP click errors "covered by nav.gnav" at the click point. WORKING:
  **React-fiber commit** — read the option's `__reactProps$` (fallback: walk `fiber.return`
  for memoizedProps), invoke `onMouseDown(fakeEvent)` with `{preventDefault(){},
  stopPropagation(){}}`; committed = combobox text swaps + `aria-expanded=false`.
- **EEO module exit button = "Review your application"**, not Continue (<employer> pattern
  re-proven on gd_vj; that module has no Continue).
- **Cover-letter editor route:** review "Add" → `/form/resume-module` →
  `/form/resume-module/additional-documents` (both paths render the editor). "Write a cover
  letter" radio pre-checked; textarea has NO name/id — select `textarea[placeholder="Type a
  cover letter"]` (filter out `g-recaptcha-response`), 0/4000 counter beside it. One MCP
  `type clear:true`, proof = `ta.value.length` exact + counter match (2261/2261 proven).
- **Byte-proof re-proven** (3rd): in-frame `fetch(a.href,{credentials:'include'})` +
  `crypto.subtle` SHA-256 vs local — 154,620 B match.
- **Tab-binding flip mid-flow:** a duplicate Glassdoor listing tab appeared during the flow
  and the daemon pin followed it (evals landed on the wrong tab; dumps returned Glassdoor
  content). Match tabs by URL pattern, re-bind, verify `location.href` before selector-less
  evals — re-proven; never trust remembered indices.

## this cycle <employer> deltas (<tracker-row>, fourth gd_vj run — recipe held, new failure shape)

- **The bounce happened at review arrival, not mid-questions.** First pass: questions Continue →
  `/form/review-module` at "100% / Preparing review" → then, with NO user action, the flow tab
  navigated BACK to the Glassdoor listing URL (still carrying `#opencode`) and a FRESH
  `applybyapplyablejobid` tab spawned at resume-selection (29%). Not a submit: no "already
  applied" gate, no dashboard tab. This is the <employer> mid-flow regression one stage later.
  **What survives a bounce:** the staged upload (radio still checked on the <employer> PDF) and
  module-committed prefills (work-auth Yes, the stale "SSO" garbage reappeared too).
  **What drops:** ALL question answers (fresh draft). q_ hashes stable across remounts (re-proven).
  Recovery that worked: re-bind by URL pattern → verify staged radio → re-click Continue (upload
  survives, no re-upload) → questions module → dump every field (expect zeros) → refill all →
  ONE clean Continue pass → review rendered AND STAYED (Application preview iframe mounted).
- **Counter readback gotcha (cost one false alarm):** reading counters via
  `t.closest('div,section,fieldset')` + matchAll + `slice(-1)` grabs SIBLING-question counters
  or aria-hidden copies → reads stale "0 / 1500" on filled fields. Walk up from the textarea in
  SMALL steps (parent loop ≤5, first container whose innerText matches `\d+ / 1500`) — both
  counter copies then read exact. Counter updates = React state bound.
- **Review body masquerade:** the smartapply page embeds the FULL Glassdoor JD + listing widgets
  at top level (10k+ chars of qualifications/bowls/footer). A body-only read can look like a
  listing page while the review shell sits in the iframe — atomic `{href, body}` reads decide,
  never body text alone (this misread cost a misdiagnosis of the first-pass bounce).
- **Cover-letter editor on this variant:** review-iframe "Add" button (JS `el.click()` works) →
  tab navigates to `/form/resume-module`, URL settles at `/form/resume-module/additional-documents`
  ONE BEAT LATE (don't re-click on the mid-transition read). "Write a cover letter" radio
  PRE-CHECKED; textarea has no name/id — `textarea[placeholder="Type a cover letter"]` (filter
  g-recaptcha-response). Exact-length verify (2268/2268 + counter "2268 / 4000"). Continue →
  back to `/form/review-module`, letter renders under "Supporting documents / Cover letter".
  An "Additional documents / Upload a file" slot co-exists — unused when pasting as text.
- **Demographic module skipped entirely** on this employer (per-employer variance re-proven;
  questions → review directly). The empty Culture Index answer does NOT render in the review
  question list — its absence is expected, not a drop.
- **Culture Index question label has NO "?"** — proximity pairing (`block.innerText.includes('?')`)
  walks PAST its block and mis-attributes the last textarea to the previous question. The LAST
  textarea is the Culture Index one; never answer it (psychometric assessment = Josh's).
- Byte-proof re-proven (4th): in-frame fetch of the Download link, HTTP 200, 155,657 B,
  sha256 `cad7e761…` match vs local.

## this cycle <employer> listing deltas (<tracker-row> — LINK-OUT variant, NOT gd_vj smartapply)

- **The listing can carry "Apply on employer site" instead of Easy Apply.** Trusted
  @ref click on it opened an IN-TAB prefs upsell modal (desired job title + "Allow
  employers to find me through Indeed using my Glassdoor resume" + job-alert
  subscribe) — no new tab, no navigation. **"Skip for now" exits without
  committing**; never enable the recruiter-visibility toggle, never fill the
  desired-title field. After Skip the tab navigated to the JV_APPLYPANE search
  page (`…SRCH…&srs=JV_APPLYPANE`) where the job pane's CTA is the real link-out.
- **Resolve the employer ATS off-browser where possible** (websearch + DNS): the
  JD's careers link text can be WRONG (<employer>'s JD linked
  `<employer-careers-domain>` — NXDOMAIN; the real Phenom host is
  `<employer-careers-domain>`, hyphenated). The real apply surface was a
  Workday wd1 candidate SPA: `<tenant>.wd1.myworkdayjobs.com/<employer-board-slug>`, req
  locatable via the CXS API (`/wday/cxs/<tenant>/<site>/jobs`, searchText=REQ).
  Deep-linking the wd1 SPA is sanctioned (Workday fills are widget-semantics, not
  bot-scored); it bypasses the whole Glassdoor dance.
- **Pin flips are FAST on this surface**: my bound listing tab navigated to a
  FOREIGN tab's survey (sibling lane's post-submit Culture Index step) in the gap
  between two evals. In-eval `location.href` before EVERY selector-less eval, and
  on foreign-origin detection STOP touching that tab (sibling's material) and
  re-open a fresh marked tab for your own lane.

## this cycle <employer> deltas (<tracker-row>, fifth gd_vj run — recipe held, variant shapes)

- **Race combobox with REAL-geometry options** (390×44 in-viewport — unlike <employer>'s 0×0
  mirrors): plain mousedown→mouseup→click dispatch does NOT open the menu (aria-expanded
  stays false); the menu OPENS via fiber `__reactProps$.onMouseUp` on the combobox
  (props list was onKeyDown,onMouseUp,onBlur,ref — try onMouseDown first, then onMouseUp,
  then onClick). With options mounted, NEITHER direct fiber `onMouseDown` on the option
  NOR a full pointerdown→…→click dispatch commits. **Working commit: eval-tag the option
  (`t.id='oc-opt-target'`), then trusted MCP `click({selector:'#oc-opt-target'})`.**
  Committed proof = combobox textContent swaps to the option + aria-expanded=false.
- **"None of the above" prefill contradiction:** the AWS multi-select arrived with 9
  selected INCLUDING "None of the above" alongside 8 real services. Scan selected chips
  for the contradiction, remove via the "Remove None of the above" button, verify the
  count drops (9→8). Keep the rest of the prefill (prior-response record) and flag at
  review for Josh.
- **Read-only email re-proven** (<employer> pattern): review shows a contact Edit link, but
  the contact-info module renders email READ-ONLY ("This is your account email. To change
  this, go to account settings." — name/phone editable only). The account email transmits;
  flag at handoff.
- **NO-letter-slot variant:** review iframe carries NO Supporting documents section AND
  direct nav to `/form/resume-module/additional-documents` BOUNCES to the flow base URL
  (applybyapplyablejobid, fresh iaUid). Conclusion: no slot on this employer variant —
  skip per the no-slot rule; sync the letter to the gmaj companion instead.
- **Route-probe bounce recovery:** the bounce re-lands at resume-selection (29%) with the
  staged upload INTACT (radio checked, "Uploaded just now") and ALL committed answers
  preserved server-side. Re-walk = Continue ×3 (questions/1 → questions/2 → demographic)
  straight back to review; contact/location modules are SKIPPED as already committed
  (questions/2 Continue jumped directly to demographic). Verify 9 radios + essay text on
  questions/1, 2 radios on questions/2, 2 radios + combobox text on demographic during
  the walk.
- **Submit button lives in the TOP document**, outside the review iframe (iframe scan
  finds none). Starts `disabled=true` with 3 recaptcha frames; invisible reCAPTCHA
  Enterprise auto-enable ~30-60s after render is expected. Halt protocol: force-disable
  + `pointerEvents='none'` + `data-agent-halt` marker on the button.
- **MCP typed click reports success unreliably on Mosaic radios** — all 8 radio clicks
  returned ok:false yet every DOM state landed. The tool's success field is not evidence;
  verify via DOM readback (`.checked` + label dump).
- **Screener question text is absent from a11y option groups** (labels truncated above
  the slice) — dump labels via a DOM fieldset/innerText walk BEFORE answering; a11y
  option order ≠ question order mapping.
- Byte-proof re-proven (5th run): in-frame fetch HTTP 200, 163,082 B, sha256 match vs
  the staged file.
- **gmaj hand-tailor fallback** (engine 3× Internal error): `clone_resume(master)` →
  regex-tolerant string patches applied across ALL string fields in one walk (content
  HTML mirrors structured.description — patch both) → scoped `set_resume` PATCH
  (section_slugs + content.title) → server re-fetch audit. Word-ban scrub: em-dash →
  parentheses/commas/colons, semicolon → period/comma, own/owner/Owned →
  behind/Keep/Ran/Delivered, project-name dashes → hyphen. Leave en-dashes (date ranges,
  official cert names). Audit visible text only (strip tags + entities).

## this cycle Please & Thank You deltas (<tracker-row>, ninth+ gd_vj run — parked at review, `.staging/please-and-thank-you/review-park.png`)

- **DIRECT-TO-REVIEW fresh-entry variant re-confirmed** (<employer> class): Easy Apply JS-click → same-tab smartapply → straight to `/form/review-module` at 100%. NO questions/EEO/salary/years/degree/consent modules — salary/years/degree answers have nowhere to land (flag at handoff). Letter slot PRESENT (Supporting documents → Add). Contact email = Indeed account email, read-only (fraud-mask note).
- **Pin-flip FALSE-LOSS trap (NEW, extends <employer> pin-flip + <employer> lessons):** a sibling lane's navigation renumbered tab indices and stole the daemon pin WHILE the flow sat at additional-documents — the settle-reverify probe landed on the SIBLING's tab and read `TEXTAREA_COUNT:0`, which looks exactly like paste loss. Recovery: `tab list` by URL pattern (never remembered index) → the flow tab was alive at the same route with the letter INTACT (1703/1703). Rule: **a settle-probe failure on a contested browser is a PIN diagnosis first, a data-loss conclusion never** — re-bind + origin-guarded re-read before any repair attempt.
- Contested-lane hygiene that worked: every acting eval carried an in-script `location.href` origin+route guard after the flip was detected; zero wrong-tab writes across the recovery.
- **atob byte-exact paste route (first-try, 1703/1703):** shell `base64 -w0` the staged letter → carry the b64 as a Code-Mode constant → in-page `atob(...)` → `HTMLTextAreaElement.prototype` setter + input/change/blur → verify length + NL count (matches `wc -l` incl. trailing newline) + tail + `Kind regards,\n<legal-name>` anchor + no literal backslash-n. The 0/4000 counter parent-walk probe read COUNTER_NOT_FOUND on this variant — counter is OPTIONAL proof here; exact-length + tail + anchors carry it.
- Byte-proof 11th consecutive: in-frame `fetch(downloadHref,{credentials:'include'})` + `crypto.subtle` SHA-256 vs local — 163,647 B exact match. Selector gotcha: attribute values with spaces MUST be quoted (`a[aria-label="Download resume"]`) — unquoted multi-word values throw SyntaxError.
- Letter render verified on the forward review render by content anchors (all paragraphs + signature block + 3 contact lines back-to-back); `Supporting documents` is the LAST review section — nothing un-filled behind it.
- reCAPTCHA = 4 frames mounted, Submit `disabled:true` in its pre-challenge cycle at park; no halt markers applied (nothing to release). 688 hands-off discipline held: no wait-polls after the final validity check.

## this cycle <employer> deltas (<tracker-row>, tenth+ gd_vj run — recipe held, parked at review, `.staging/<employer>/review-park.png`)

- **Sliced-name fill bug (cost 2 failed calls):** inventory dumps that display field names via `name.slice(...)` give TRUNCATED names — exact-equality fill/lookup on them misses silently (returned MISSING with no error). Fix: re-query full names before filling, or match with `indexOf(prefix) === 0` (prefix), never `=== truncated`.
- **Radio-group verify bug:** `radios.find(r => r.name.indexOf(prefix) === 0)` returns the FIRST radio in the group (usually the Yes option) — verifying a No answer on it reads STATE_DRIFT. Scope radio verification by `value` (`=== '0'`), not by group-first.
- Same-tab entry ×3 (<employer>, <employer>, <employer>): Easy Apply JS-click navigates the BOUND tab; no re-bind needed; sibling-lane tabs in the same browser are off-limits (origin guard on every eval).
- Shape variance (this employer): NO EEO/demographic module (questions/3 → review directly); NO years/degree fields; salary = plain text input; start date = free text ("Two weeks from offer" bound fine); 2 REQUIRED essays + 3 required certification radios (privacy Confirm / accommodation I understand ×2) + REQUIRED AI-notetaker Yes/No → answered **No** per the AI/recording-opt-in consent rail (asterisk forces an answer, not a Yes).
- Letter slot present (Supporting documents → Add → top-level nav to additional-documents); "Write a cover letter" radio pre-checked; atob b64 paste byte-exact first-try (1646/1646, 16 LF, sig + contact-block anchors) — dash-safe by construction.
- Byte-proof 12th consecutive: in-frame fetch Download + crypto.subtle SHA-256 = 163,703 B exact match.
- Render carried master prose with "owner"/"Own the reliability"/"Owned AWS infrastructure" (summary + projects + work rows) — master content, FLAG at handoff only, never a lane rewrite.
- Park: Submit `disabled:true` in top doc + 3 reCAPTCHA Enterprise frames (2 anchors + bframe); no halt markers applied (P&T precedent held); flag invisible-captcha auto-arm for Josh.

## Failed / do-not-retry (accumulated)

- Clicking **"Upload a different file"** (or any styled upload button) BEFORE the upload
  call — the click opens the native chooser on Josh's DESKTOP (portal window, not web
  content; the agent cannot click it) and the flow blocks until a human picks a file.
  Leaked twice (<employer> this cycle, <employer> this cycle) — Josh's correct picks completed both
  uploads and byte-proof passed; the upload tool alone on `input[type=file]` is the
  recipe (SKILL §2). If a dialog is already open: report at once with the exact file
  path to pick — never fill silently past it.
- curl on the attachment URL (0 bytes, session-bound) — use the in-frame fetch.
- Heuristic login-state selectors on Glassdoor listing pages (false negatives) — the Easy
  Apply click is the direct probe; it either opens the smartapply tab (no login needed) or
  a sign-in modal (then Bitwarden on the modal).

## this cycle <employer> deltas (<tracker-row>, second gd_vj run — recipe held, corrections)

- **"Add supporting documents" is a TOP-LEVEL navigation**, not an in-iframe editor: the
  button navigates the same tab to `/form/resume-module/additional-documents` and the old
  review iframe reads back `about:blank`/empty mid-transition (don't misdiagnose as a
  broken click). After its Continue, the flow returns to `/form/review-module` and the
  letter renders in the iframe's "Supporting documents / Cover letter" section.
- Cover-letter editor on that module: "Write a cover letter" radio PRE-CHECKED + one plain
  visible textarea (filter out the hidden `textarea[name=g-recaptcha-response]` when
  targeting), MCP `type` clear:true binds, exact-length verify worked (2222/2222). An
  "Additional documents / Upload a file" slot co-exists for real files (PDF/DOCX/images) —
  unused when pasting the letter as text.
- **Flow variance: demographic/EEO module is per-employer, NOT guaranteed.** <employer> went
  resume-selection → questions → review directly (<employer> had demographic-questions in the
  order). Don't wait for an EEO module that never mounts.
- Screener prefills re-proven: work-auth radio arrives prefilled (Yes, matched the answer
  bank); a YEARS numeric field carried a STALE prefilled 12 — overshooting the JD gate and
  the 8-claim. Verify every prefilled value against the answer bank, fix in place.
- Module exits via JS `el.click()` on Continue WORK on gd_vj (no trusted-click requirement
  on this variant); proof = `location.href` transitions between module routes after the
  click (client-side URL updates lag one beat).
- Byte-proof re-proven: 161,273 B, sha256 match on <employer>-Resume.pdf.
- Reading the review via `main.innerText` (shell only — everything is in the iframe).

## this cycle <employer> fill-lane deltas (<tracker-row> — lane verification pass over a parent-prep draft)

- **Resumed-draft shape:** Easy Apply on a posting with an existing server-committed draft
  (earlier prep pass) lands at resume-selection (100%) and each Continue walks an
  already-complete module straight to Review — module percentages are POSITIONS, not
  completeness. Re-verify committed answers on the review iframe; do not assume an empty draft.
- **Essay repair recipe (review → "Edit answers to questions from the employer" → questions):**
  textboxes carry aria-labels = question text; MCP `fill {selector:'@ref', text:<FULL corrected
  text>, clear:true}` binds — verify by iterating ALL textareas and matching VALUE content
  (banned string gone + replacement present); locating by aria-label via
  `querySelectorAll('textarea, input[type=text]')` + attribute match MISSED (returned null —
  match on values instead). Dispatch blur/focusout on the filled field, then the exit button is
  **"Update"**, not Continue. Verify on the forward review render (iframe string probes).
  Same-night repairs: "four dermatology firms" → "multiple dermatology firms" (factual
  sourcing — resume says multiple; humanize gates don't catch unsourced numbers) and
  "my own product" → "givemeajob.ai" (ownership-speak word-ban; naming the product is also
  the stronger specificity anchor).
- **Review iframe unmounts during SPA transitions:** after Update/Continue the
  `iframe[title*=Application]` disappears for several probe cycles (`contentDocument.body`
  falsy → sentinel string). A NO_IFRAME readback is a transition artifact — re-probe before
  diagnosing; identity = URL at `/form/review-module` + iframe re-mounted with expected strings.
- **Parked-state pin flips:** a sibling lane's marker tab (DIFFERENT posting, `#opencode`-tagged)
  took the daemon pin while this application sat parked at review — probes began returning the
  foreign tab's URL/content. Diagnose by checking `location.href` against the expected module
  URL FIRST; recover with `tab_switch` back + full state re-verify (review strings, Submit
  present, captcha frames). The parked draft is server-committed — a surrendered tab is
  recoverable via re-entry (Easy Apply → draft resumes).
- **gmaj PDF ≠ gmaj JSON:** the `download_resume` PDF render can carry wording that differs
  from `get_resume` JSON for the SAME resume id (JSON "systems supporting SaaS workloads" vs
  PDF "systems that host SaaS workloads"). The PDF is the artifact of record (what the
  employer receives) — verify staged-file identity against the PDF (`pdftotext` + sha256),
  never against the JSON. Re-uploading the downloaded PDF into a draft already holding the
  same bytes is a harmless no-op that proves provenance.
- **Companion sync rule:** when a draft's cover letter was pasted by an earlier writer,
  `set_companion` the ATTACHED text back onto the tailored resume so the tracker copy matches
  what went out (two writers, one tracker copy).

## this cycle <employer> deltas (<tracker-row>, sixth gd_vj run — recipe held, new paste trap)

- **Cover-letter paste trap (NEW failure mode, cost one re-paste):** the paste string built in
  Code Mode as `blocks.join("\\n\\n")` embeds LITERAL backslash-n (4 chars/gap) — textarea read
  2225 vs expected 2211 (+2 × 7 gaps). Working: `join("\n\n")` with REAL newlines, then verify
  exact length + no literal `\n` substrings + counter match before Continue.
- Easy Apply on this listing was a PLAIN BUTTON — `data-test="applyButton"` absent (<employer>
  selector); fallback = text-match `/easy apply/i` on buttons. Snapshot ref trusted click worked.
- Questions module = 3 checkbox-pair questions only (bg-check consent / work-auth / sponsorship):
  fresh instance left consent + work-auth EMPTY (fresh-draft trap re-confirmed), sponsorship
  prefilled No and matched the bank. JS `input.click()` on the value="1"/"0" inputs binds; DOM
  readback is the only proof (re-proven).
- NO comp/salary question anywhere in the flow — a no-band anchor has nowhere to land; NO EEO
  module (per-employer variance); NO essays.
- Supporting-documents slot PRESENT on this variant (<employer>'s no-slot variant is not universal):
  review "Add" → additional-documents → "Write a cover letter" radio pre-checked → paste +
  exact-length verify + counter → Continue → renders under "Supporting documents / Cover letter".
- Byte-proof re-proven (6th): in-frame fetch HTTP 200, 89,789 B, sha256 match vs staged PDF.
- Halt protocol re-applied cleanly: Submit in TOP document, `disabledBefore=true` (captcha-gated,
  4 recaptcha frames), force-disable + pointerEvents none + data-agent-halt marker.
- gmaj tailor engine 2× Internal error → hand-tailor path (clone of master 37) worked again;
  full banned-string walk incl. summary rewrite passed all gates (0 em-dash/semicolon/own/shipped).

## this cycle <employer> deltas (<tracker-row>, applybyapplyablejobid member-session variant)

- **Easy Apply trusted-click NO-OP record:** 2 MCP trusted clicks on FRESH a11y refs of the
  Easy Apply button (`data-test="easyApply"`, enabled, uncovered, `coveredBy: self`) silently
  did NOTHING — no modal, no nav, no new tab. **JS `el.click()` on the button navigated
  same-tab** to `applybyapplyablejobid` immediately. On GD listing pages: probe trusted click
  once, then JS-click without ceremony. (In-tab nav = binding survives; verify href after.)
- **"Preparing review" stall → same-URL reload recovery (NEW, <tracker-row>):** review-module stuck
  at "100% / Preparing review" ~5.5 min, no iframe (srcdocLen 0), draft API responding fine.
  `location.reload()` re-entered at resume-selection (29%) with ALL committed state surviving:
  staged upload radio still checked + preview rendering, questions-page answers intact by
  `q_` hash (the `_r_` DOM ids renumber — read by NAME hash after remount), and the Country
  combobox fiber commit held. Clean re-pass (Continue ×3) → review rendered on the second
  pass at ~40s. Same-INSTANCE reload preserves; only fresh-instance spawns drop answers.
- **Mosaic typeahead click-through append trap (<tracker-row> lesson in a new shape):** trusted
  click meant to focus the Country typeahead input did NOT move focus (input stayed "",
  focus remained on the date field), and the follow-up `type` call appended "United States"
  INTO the date field ("12/16/2026United States"). Settle-reverify caught it; clear+retype
  repaired. Rule: after ANY type aimed at a combobox, read back THE TARGET FIELD's value
  before the next write.
- **Country combobox (questions module):** menu container renders `display:none` with all
  256 options at 0×0 — invisible a11y mirrors (<tracker-row> Race/Ethnicity shape, non-EEO field).
  Dispatch mousedown→mouseup→click on the wrapper div does NOT open it (wrapper has no
  combobox role). WORKING: fiber `__reactProps$.onMouseDown(fakeEvent)` on the option node
  (handlers: onClick/onMouseDown/ref). **Readout: wrapper div textContent carries the value
  while the search input stays ""** (react-select buffer pattern) — verify via closest div
  whose innerText contains the field label, not via input.value.
- **Cover-letter slot can be fully absent** on this variant: review iframe actions are only
  Edit / Download / filename — NO Supporting-documents section at all (<employer> had no-slot,
  another variant had it; per-employer variance is real). Probe once, skip per lane rule;
  the letter rides set_companion on the tailored resume.
- **Question-shape variance:** only 2 screener radios (work-auth Yes / sponsorship No, both
  prefilled correctly and surviving reload) + 9 custom questions (pay textarea, address
  block ×4, country combobox, LinkedIn, referred-by, date, website). NO comp presets, NO EEO
  module, NO tech multi-select, NO essays. Stale "Desired Pay" carryover (140000, BELOW the
  band floor) was prefilled — verify carryovers against the comp rule every time.
- Byte-proof re-proven (7th): in-frame fetch HTTP 200, 164,924 B, sha256 match vs staged PDF.
- Review date re-renders DD/MM ("16/12/2026" for 12/16/2026) — locale display, same date.

## this cycle <employer> deltas (<tracker-row>, seventh gd_vj run — recipe held, new shapes)

- Easy Apply on this listing = `BUTTON[data-test="easyApply"]` (`applyButton` absent; <employer> selector re-proven).
- patchright on glassdoor.com → HTTP 403 `__cf_chl_rt_tk` "Security | Glassdoor" (<employer> lesson re-proven live) — GD legs stay on fills-Helium.
- **Resumed draft landed STRAIGHT at review-module (100%) with a WRONG resume pre-attached** (last-used file-only PDF from a previous application — <employer>'s). Repair path proven: review-iframe Edit (`aria="Edit resume"`) → resume-selection → MCP upload on hidden `input[type=file]` → filename swaps in-place + "Uploaded just now" → Continue. Post-upload the radio labels AND `input.files` read EMPTY for ~3.5s (mid-render artifact) — settle, re-read, then diagnose; do not re-upload.
- **agent_browser_type "Connection closed" (MCP server restart mid-call) ≠ paste failure**: the text had fully bound server-side — on reconnect verify textarea `value === expected` / length BEFORE re-typing.
- This employer variant: NO screener questions at all (review = Contact / Resume / Supporting documents only) — years/pay/sponsorship/degree answers have nowhere to land; enter nothing, flag at handoff. Cover-letter slot present: paste → exact-length + counter + `ta.value === expected` readback (2118/2118, "2118 / 4000").
- Submit read `disabled:false` pre-captcha-mount, `disabled:true` after the enterprise challenge frames rendered (they mount late) — apply the halt protocol regardless of the disabled read. Byte-proof re-proven (8th): 166,318 B sha256 match vs staged PDF.
- **Follow-up repair (same row, parked-at-review): letter rendered as a text blob — line-start `- ` dashes were STRIPPED from the stored value at paste time while all 22 `\n` survived** (raw ta.value: 2118 chars, 22 \n, `(^|\n)- ` matches 0; canonical with dashes = 2130). The render was NEVER the problem: review div is `white-space: pre-wrap` and `innerText` NL count === `textContent` NL count → newlines render for the recruiter too; the blob was purely the six unmarked principle lines wrapping marker-less in a 380px box. Diagnosis recipe: raw `ta.value` regex `(^|\n)- ` + rendered-verify via `innerText.split('\n').filter(l => l.startsWith('- '))` on the review `div.e1wnkr790`. Previous lane's "exactMatch true" was against a normalized string — exact-length alone does NOT prove dash presence.
- **Dash-safe re-entry (proven):** build the letter as a Code-Mode lines array → inject `JSON.stringify(JSON.stringify(LINES))` → in-page `JSON.parse(...).join('\n')` (byte-exact transport, no escaped-\n class) → HTMLTextAreaElement prototype setter + input/change/blur → write-time verify (length + \n count + dashLines) → settle-reverify after ~20s → counter shows N/4000 → Continue → review div re-check (dashStartLines 6, innerText NL 22) + viewport screenshot (scrollIntoView on the section — iframe is full-height, scroll propagates to the TOP document; iframe scrollingElement stays 0).
- **Review-Edit → module → Continue round-trip LOSES the Submit halt marker**: after return the button is still disabled + pointerEvents:none, but `data-agent-halt` is GONE (SPA re-rendered the button). Re-apply the full halt protocol (disabled + pointerEvents + marker) after ANY module excursion — AND release the whole halt at the final handoff: it blocks Josh's click too (this cycle he hit pointer-events:none + the marker on the live Review page; un-halt = eval over top doc + iframes targeting `[data-agent-halt]` → removeAttribute + `style.pointerEvents=''` + `disabled=false`, verify `disabled:false` / `pe:auto` / marker absent). Mid-flow parks keep the halt; the releasing party is whoever hands off to Josh.
- Park-state verification on review: NO radio inputs exist in the review render (selection committed upstream) — verify the resume via the Resume section's filename text (`<employer>-Resume.pdf` heading + Download link), not radio reads.

## this cycle <employer> deltas (<tracker-row>, eighth gd_vj run — recipe held, new shapes)

- Entry: `button[data-test="easyApply"]` navigated **SAME-TAB** (no new tab this run — binding survived, no re-bind needed) to `applybyapplyablejobid` → client-side to resume-selection. Stale-PDF pre-attach re-confirmed (<employer>'s `<employer>-Resume.pdf` pre-checked) — upload tool on hidden `input[type=file]` swapped in-place (label → new filename + "Uploaded just now" + radio.checked; `input.files` read 0 = known mid-render artifact).
- **Screener prefill can UNDERSHOOT the resume:** "experience building AI-powered tools, agents, or RAG systems" arrived pre-checked on the prototypes/POC option while the resume claims a production LLM rules engine (4,000+ physicians). Verify prefills against RESUME TRUTH, not just the answer bank — a stale conservative prefill costs the strongest claim. Other prefills (work-auth Yes, sponsorship No, observability option-1) verified correct.
- Question-shape variance (this employer): 5 radio fieldsets (work-auth / sponsorship / AI-RAG tier / observability tier / US-based + in-person final interview) + 2 REQUIRED rich-text essays (LLM platforms + most substantial build w/ model names; reusable self-serve tool for non-engineers w/ adoption tracking) + LinkedIn/website text inputs prefilled from profile. NO comp/years/start/relocate/degree questions, NO demographic/EEO module (variance re-confirmed) — pay/years answers had nowhere to land, flag at handoff.
- Essay textareas = `textarea[name="q_<hash>"]` (stable across remounts), MCP `type clear:true` binds, exact-length equality (610/699) verified after write. Essays drafted from playbook APPROVED FACTS only; humanize + ai-check gates (Human 0/27 both).
- Letter editor route re-confirmed (review "Add" → top-level nav to `/form/resume-module/additional-documents`): "Write a cover letter" radio pre-checked, textarea = `textarea[placeholder="Type a cover letter"]`. **Setter paste STABLE on this variant** (no settle decay: len 2130 / NL 22 / dashLines 6 held across an 18s settle + counter "2130 / 4000"), JSON-transport recipe delivered dashLines 6 first try; review render dashStart 6 + NL intact + screenshot proof.
- **Code Mode inject escape trap (cost one aborted call):** building the JSON-transport eval as a JS template literal, `arr.join('\n')` becomes a REAL newline inside the page script → SyntaxError before the eval runs (paste never executed — verify before re-typing). Escape as `join('\\n')` in the builder. Same class: regex `\\n` needs `\\\\n` only when double-wrapped.
- Code Mode eval result path: payload at `ev.response.data.result` (string, parse ONCE) — `ev.result` is undefined and double-`JSON.parse` throws "Unexpected identifier object".
- Submit at park: **VISIBLE reCAPTCHA v2 anchor** (256×60 frame + 3 siblings) with `disabled:true` + `pointerEvents:none` persisting past a 50s wait — the <employer> visible-captcha variant, NOT the invisible auto-enable one (<employer>/<employer>). Do NOT force-enable: the site's own gate arms the button when the human checks the box; `data-agent-halt` absent (none applied). aria-invalid 0 form-wide.
- Byte-proof 9th consecutive (165,426 B sha256 match vs staged PDF).
- gmaj: full-doc `set_resume` re-confirmed safe (all six sections intact post-write; top-level content.skills dropped = expected, section list authoritative, count verified 42). Scoped-PATCH wipes un-listed sections (<employer>) — full-doc used for ALL repairs incl. the article fix.
- Bracket-fill mechanics bug (fixed in-session): sequential article-aware replacement emitted "a n Algolia" (capture group `a ` already carries the trailing space; appending `'n '` doubles it). Post-pass `split('a n Algolia').join('an Algolia')` repaired; gate: leaf-walk for `[` (NOT `JSON.stringify().includes('[')` — array brackets false-positive) + vowel-article scan (`\ba\s+[aeiou]`).
