# Indeed SmartApply member-session variant — attestation-page wedge + fiber store walk (this cycle, <employer> #<tracker-row>, parked at review)

Companion to `30_smartapply_review_draft_mechanics.md` (draft state, iframe review, submit enablement).
Surface: fills-Helium (mcp-fills wrapper), agent-browser MCP. patchright is BLOCKED on indeed.com
(hard Cloudflare "Additional Verification Required", no interactive widget, reload-proof ×2) —
Indeed legs stay on fills-Helium; patchright stays Workday-class.

## Flow shape (member-session, viewjob → Apply with Indeed)

Entry: viewjob page → trusted click `data-testid="viewjob-indeed-apply"` → SAME-TAB nav to
`applybyapplyablejobid` (fresh iaUid) → client-side to `/form/preflight-check`. Member session was
already live in the fills profile (no auth wall). Stale-PDF carry re-proven: preflight showed the
PREVIOUS application's file; swap happened later via review → Edit (below).

## Module order seen

preflight → questions/1 (phones: Mobile + Home, each = country combobox + number, numbers prefilled)
→ questions/2 (4 essays, 3 required) → questions/3 (attestation: checkbox + AI-optout radio +
e-signature text) → demographic-questions/1 (EEO) → review-module (100%).

## Country combobox (questions/1) — working recipe on THIS variant

gd_vj-era fiber `onMouseDown` on 0×0 option nodes does NOT commit here (fired, no bind). Trusted
click on an off-viewport option (option rect y≈10865, page-bottom popup) collapsed the menu without
committing ×1. Working ladder:

1. Open: fiber `__reactProps$.onMouseUp(fakeEvent)` on the combobox div (its props: onKeyDown /
   onMouseUp / onBlur). `aria-expanded` reads false in the SAME eval — always re-read in a SEPARATE
   settled call (one-beat lag, re-proven).
2. Type-to-filter: MCP `type` into the SCOPED search input
   `#Popup-<id> input[placeholder="Search to select an option"]` (two popups per page — scope or
   you hit the sibling). Exact text "United States" collapses 240 options to 1.
3. Commit: tag the filtered option (`o.id='oc-opt-target'`), `scrollIntoView({block:'center'})`,
   coverage-check `elementFromPoint` at rect center === the option, THEN trusted MCP click on the
   tag selector. Committed = combobox div textContent swaps + `aria-expanded=false`.
   (0×0 geometry when closed; 388×44 real geometry when open + scrolled into view.)

## Attestation page wedge (questions/3) — the silent-Continue trap

Page carries THREE controls, not two: attestation checkbox (q_fa087a97… class), AI-optout radio
group (values N/Y), and a REQUIRED e-signature TEXT input ("Please type your full name. *", 0/255,
id `text-question-input-_r_N_`). The signature field is easy to miss: body-text dumps truncated
before its label, and label-class widget scans skip plain text inputs.

- Symptom: Continue silently no-ops (×4 across JS + trusted clicks), at most ONE visible generic
  error "Answer this question to continue." whose error-node id suffix (`…-_r_18n_`) names ONE
  unbound field even when several are unbound.
- JS `input.click()` bound DOM `.checked` but NOT React state (store gap). Trusted MCP click on the
  input binds the store (error node cleared on the beat after). CAUTION: a trusted click on an
  already-bound checkbox TOGGLES IT OFF — read state before re-binding.
- Fiber `onChange` direct invocation also fires clean (`props.onChange({target: el, currentTarget:
  el})`) but is unnecessary once trusted clicks bind.

## Fiber store walk — the decisive diagnostic (generalizes to all Mosaic questions pages)

When Continue no-ops with zero/ambiguous errors, stop guessing and read the form store:

```js
// walk up from ANY control on the page
let f = el[Object.keys(el).find(k => k.startsWith('__reactFiber$'))];
while (f) {                       // f = f.return, cap ~60 hops
  let memo = f.memoizedState;
  while (memo) {                  // memo = memo.next, cap ~30
    const s = JSON.stringify(memo);
    if (s.includes('<q_hash_or_name>')) {
      const st = memo.memoizedState || memo;      // {showErrors, fields:{}}
      // st.fields[<key>] = {value, errorVisible, errorText, touched, dirty}
      // value shapes: string (radios/text), [val,val] (checkbox multi), "undefined" = optional-unset
    }
    memo = memo.next;
  }
  f = f.return;
}
```

On questions/3 the walk revealed `fields.q_c89b…` (signature) with `errorVisible:true` while the
other two read bound — filled it via MCP type ("<legal-name>", legal name per application
context), store re-verify showed all three clean, Continue advanced first try.

## EEO module (demographic-questions/1)

- genderVsid / ethnicityVsid / veteranVsid = NATIVE radios, bind by VALUE (SYS:WFN26:* / SYS:4:* /
  Y-N-D), `input.click()` verified at DOM; store keyed by the radio NAME (not q_ hashes).
- Race = checkbox "I decline to identify my race and ethnicity" (store value
  ["declineEthinicityAndRace"] — Indeed's own typo, theirs). When checked, the Race dialog combobox
  stays UNSET and is EXEMPT: store shows `raceVsid: "undefined"` with `errorVisible:false`,
  `showErrors:false`. Do NOT open/fill the combobox (its 6 options carry no decline entry anyway).
- Disability: opt-in checkbox "I understand I have the option to disclose…" mounts 3 CUSTOM radios
  (ids `single-select-question-_r_N_-0/1/2`, type=radio but ABSENT from `input[type=radio][name…]`
  scans when unnamed — enumerate by id prefix) incl. "I Don't Wish To Answer". Store key
  `disabilityStatusVsid` = "SYS:6:503" after click.
- Exit button = "Review your application" (NOT Continue — <employer>/gd_vj pattern re-proven).
- Two Indeed-data consents on the page (save-answers-prefill / share-with-Indeed): optional, left
  unchecked.
- Store verify: same fiber walk keyed on `genderVsid` — all fields err:null + showErrors:false.

## Review module + resume swap

- Review iframe: `iframe[srcdoc>1000]` → `contentDocument.body.innerText` (~21k chars). Edit
  buttons carry aria-labels ("Edit contact information" / "Edit resume" / "Edit answers to
  questions from the employer" / "Edit voluntary self-identification") — in-frame JS click works.
- Resume swap (stale-PDF repair): aria "Edit resume" → `/form/resume-selection-module/resume-selection`
  ("Review your resume", stale file "Uploaded 1 hour ago", buttons incl. "Tailor with AI" — NEVER
  touch) → "Use a different resume" (JS click by exact text) → "Choose a resume" dialog mounts
  `input[type=file][accept=".pdf,.doc,.docx"]` → MCP `upload` DIRECTLY on that selector (no radio
  rows on this variant) → dialog shows "Uploading…" → settles to "<file> / Uploaded just now" and
  the module preview swaps to the new file's header → Continue back to review.
- Byte-proof 10th consecutive: review Download link (`apply-preview.indeed.com/…attachment…`,
  session-bound — curl reads 0 bytes) fetched IN-FRAME with `credentials:'include'` →
  `crypto.subtle` SHA-256 vs local file hash: HTTP 200, byte-count + full-hash exact match.
- AI-optout question on the attestation page ("I wish to optout from having my resume reviewed by
  AI…"): judgment answer = **No** (do not opt out) — consistent with an AI-forward candidate
  profile; the JD itself is AI-native. Flag at handoff.
- No-letter-slot variant: review iframe has NO Supporting-documents section AND resume-selection
  has no Add button (×2 evidence = skip per no-slot rule); letter rides the gmaj companion
  (`download_resume {type:'cover_letter', format:'pdf'}` is the existence probe — txt/docx are
  resume-only and throw).
- Contact email = the Indeed ACCOUNT email (review "Edit contact information" exposes only
  first/last/phone per prior variants) — flag when it differs from the answer-bank email; the
  resume PDF header carries the preferred address.
- Submit: top-document "Submit your application", invisible reCAPTCHA Enterprise auto-enable
  (enabled + `pe:auto` + 2 captcha frames at park, ~0 halt markers). Final-park rule: NO halt —
  leave the site's own state for the human click.

## Correction pass (this cycle, same flow — essay rewrites via review → Edit answers)

- **Edit path button renames: Continue → "Update"** on questions pages entered via the review
  Edit route (same `data-testid` as Continue, different label — find by exact text "Update").
- **Edit-path re-entry order:** review → in-frame aria "Edit answers to questions from the
  employer" → questions/1 → Update → questions/2 → Update → questions/3 → Update → review DIRECT
  (the EEO demographic module auto-skips on edit re-entry — its answers are committed server-side;
  don't wait for it).
- **`_r_` ids renumber on every remount** — locate fields by stable name hash
  (`input[name="q_<hash>"]`), never by a remembered `_r_N` id (the signature input's
  `text-question-input-_r_193_` from the first pass did not exist on the second).
- **First-type append trap on the edit path:** MCP `type {clear:true}` on a textarea's FIRST write
  after edit re-entry can fail to clear and APPEND instead (old 807 + new 769 = 1576 detected by
  exact-length check). Repair: in-eval `el.focus()` + `el.select()` + `document.execCommand('delete')`
  (verified `value.length === 0`) then retype. Write-time exact-length verify on EVERY essay catches
  it immediately.
- Standing essay-source rule recorded in playbook essay bank + operator.md item 9: experience
  essays never cite the unemployment-era product; <employer> AI / <employer> only.

## Re-verification pass (this cycle, second lane ~2h after the park)

A later lane re-verified the parked application instead of refilling. Parked smartapply review
state survived ~2h + sibling-lane tab churn intact; re-entry is NOT needed when the review tab
still lives. Re-verify recipe (all on the bound tab, one guarded eval each):

1. Bind (`tab_switch tN`) → eval guard on `location.href` contains `review-module` (atomic
   verify-and-act; parallel-lane doctrine).
2. Ground truth = `iframe[srcdoc>1000]` → `contentDocument.body.innerText` (~21k chars). Scan
   BANNED WORDS scoped: essay violations live only in the answers block (master-resume
   work-history prose legitimately carries "Owned ..." bullets + the givemeajob.ai work row —
   his resume, his call; do NOT flag those as essay-rule misses).
3. Fresh byte-proof every lane: review Download link fetched IN-FRAME `credentials:'include'` →
   crypto.subtle SHA-256 vs local staged file (11th consecutive exact match).
4. Park state: submit `disabled:false` + computed `pe:auto` + 0 `[data-agent-halt]` top doc AND
   srcdoc iframe + exactly 2 recaptcha.net Enterprise frames (anchor+bframe) = ready park.
5. Disability render nuance: the review shows the radio-group LABEL ("Select Disability Status")
   followed by the committed value ("I Don't Wish To Answer") — the label is not an unanswered
   placeholder. Read the full window before diagnosing.

## Master placeholder structure (discovered this pass)

The ten `[category]` placeholder bullets live in the MASTER's **work-history** section
(`sections[slug="work-history"]`, one bracketed bullet per row, mirrored into
`structured.description`) — NOT in the projects section, despite operator.md item 5 saying
"project bullets". Gate walks and per-row diffs must target work-history `items[].description`
`<li>` slots; the projects section carries real (unbracketed) content identical between master
and clone. Clone 161 fills re-verified category-matched: TypeScript/CloudWatch/Jenkins ·
custom-event-pipeline/PostgreSQL/Next.js · ModMed/SageMaker · OpenAI-API/JSON/Django ·
Python/Snowflake/SageMaker · Jenkins/AWS-text-extract/MySQL · Node.js/CRM · Stripe/Excel ·
PostgreSQL-FTS/Stripe/feature-flags · Vue/Flask. Every fill tech mirrors into the skills list
(+3 adds: Claude Code, Snowflake, LLM Evaluation → 42 vs master 39, at the ±3 boundary).
