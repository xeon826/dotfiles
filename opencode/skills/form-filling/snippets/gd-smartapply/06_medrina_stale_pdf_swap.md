# gd_vj variant deltas (this cycle <employer>, <tracker-row>, parked at review)

## Flow shape (9th gd_vj run)

- Glassdoor Easy Apply click → **silent new tab** (`smartapply.indeed.com/beta/indeedapply/applybyapplyablejobid?…&iaUid=…`, lands at `resume-selection-module/resume-selection`). Re-bind by targetId; the MCP `open` call can hit `tab_gone` from a stale baked binding — `tab_new` re-binds cleanly.
- **The flow AUTO-ADVANCED past resume-selection while the agent built the resume off-browser** (~4 min): came back to find `questions-module/questions/1` at 43% with the STALE library resume (yesterday's clone) staged+checked. Never assume the module waits — inventory URL-first on every return.

## Resume swap via review Edit (recipe re-proven, 4th consecutive)

- Review content lives in a **srcless same-origin iframe** (`document.querySelectorAll('iframe')[0].contentDocument`; main innerText is an 874-char shell). Buttons identifiable by aria-label: `Edit contact information` / `Edit resume` / `Edit answers to questions from the employer` / `Add supporting documents`.
- Edit-resume click → SPA transitions to `resume-selection-module/resume-selection` (verify via eval `origin`, top URL lags). Hidden `input[type=file]` present; NEVER click "Upload a different file"/"Select file" (native chooser).
- MCP `upload({selector:'input[type=file]', files:[…]})` → proof = radio `label[for=id]` text + "Uploaded just now" + preview render signature. `files.length` untested/assume-0 (variant precedent). Upload replaces in place — same radio slot re-binds to the new file, stays checked.
- Continue → review rebuild → **render-signature verify on the forward render**: filename + title + skills-line order scoped to the `Skills` substring window (721 chars). Unscoped order checks FALSE-FLAG: summary prose contains AWS/FHIR earlier than the skills line.

## **gmaj PDF download = STALE-RENDER HAZARD (new, cost one wasted upload cycle)**

- `download_resume` **can serve a WRONG cached PDF immediately after `set_resume`** — first download (14:50:22, write landed 14:50:15, single version on the resume) rendered a DIFFERENT resume's content (GitHub/Jira skills, no K8s/Grafana — looked like resume-139's render) with the CORRECT new title. JSON re-fetch gate passed (42 skills, correct) — **the JSON gate does not cover the PDF**.
- **New gate: pdftotext the downloaded PDF and verify title + skills-line signature BEFORE staging it anywhere.** Fresh download minutes later rendered correctly; re-upload through the same `input[type=file]` replaced cleanly (render signature flipped on re-verify).

## Questions module (this variant)

- Rich-text screeners are TEXTAREAS (`textarea[name="q_<hash>"]`): native setter + input/change/blur binds; prefills from previous applications CAN appear ("To save time, we may start with your previous responses") — **verify every prefill** (work-auth "Yes" carried correctly here).
- Yes/No screeners = radio pairs with numeric option values; `input.click()` binds. Mosaic race combobox (`aria-haspopup="dialog"`, testid `input-q_<hash>-select-list-select-list`): mousedown+mouseup+click opens; options are LIs in a `[role=dialog]`; **trusted MCP click on `#_r_N_` commits** (combobox text verifies); dialog remains in DOM as a 0×0 invisible shell afterward — check `rect.width>0` before calling it an overlay problem.
- EEO here: Race = combobox with "-Elect not to Choose" (decline), Gender + Veteran = radio groups. Bank answers applied.
- No salary/comp field anywhere in this flow (flat-$130K posting — nothing to anchor; consistent with checkbox-pair light variants).

## Cover letter slot (Supporting documents → Add)

- `additional-documents` module: "Write a cover letter" radio PRE-CHECKED + textarea `[data-testid=cover-letter-radio-card-text-area]` + counter "N / 4000"; "Apply without a cover letter" radio is the alternative.
- **Lines-array → JSON-inject → in-page `join('\n')` → setter + events** held byte-exact: 2130/2130, 23 lines, **6 dash-lines preserved** (<employer> dash-strip trap re-confirmed avoided), no literal `\n`, counter equality. Static letter rides unmodified.
- Review render shows the letter under "Supporting documents / Edit / Cover letter" — anchor on `Hello,` + `violent psychopath` + `Marie Forleo` + phone tail.

## Park state (proven end-state)

- Submit lives in TOP doc only (iframe has none): `disabled:false, ariaDisabled:null, pointerEvents:auto, width=414` = park-ready. `data-agent-halt` count 0 in both docs (never applied → nothing to release; <employer> re-apply-after-excursion rule satisfied trivially — verify counts at park).
- Review render line-wrap artifacts: hyphenated wraps render as "Redis- backed" — grep flex on hyphen-adjacent phrases, never conclude MISS from a single exact phrase.

## Per-widget timebox note

Race combobox resolved in 3 calls (open → settle-re-probe → trusted option click); no module wedges this run. Auto-advance + stale-PDF were the only incidents, both recovered in-flow.

## SUBMIT (this cycle, Josh-authorized, submitted + confirmed)

- Self-verify-before-click held: full review re-inventory green (contact/resume chip/letter 2130+6 dashes/screeners/Submit enabled/halt 0-0). One check false-negative lesson: 400-char answer windows swallow the NEXT question's answer — tight windows (240 chars) only.
- **HAR submit-proof endpoints**: `POST apis.indeed.com/graphql` `operationName:"SubmitApplication"` (applyId in variables) HTTP 200 ~0.5s after click = THE submission call; then `POST post-apply-api.indeed.com/post-apply/v1/trigger` `{encryptedApplicationId}` 200; conversion pixel `gdc.indeed.com/conv/orgIndApp?...&ia_action=applied` 200 + DoubleClick/ispot `job_apply` pixels. Confirmation = `post-apply` URL + title "Your application has been submitted | Indeed", Submit unmounted. No on-screen confirmation number; applyId prefix is the closest reference.
- Post-apply screen shows a profile-visibility upsell ("Employers can find you… Save") — Indeed ACCOUNT state, never touch (shared profile, sibling lanes).
- Mark-then-trusted-click on top-doc Submit (`#oc-submit-target`) armed + clicked clean; recaptcha enterprise (invisible) auto-armed on submit — no interaction needed.
