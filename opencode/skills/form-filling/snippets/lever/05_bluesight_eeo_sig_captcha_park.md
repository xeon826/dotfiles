# Lever deltas — <employer> GenAI-Prism (this cycle, <tracker-row>, CAPTCHA-parked)

Board: jobs.lever.co/<employer>, guest apply at `/apply` (no account wall). Recipe base: `lever/01`–`04`.
Builds on `lever/02` (bracket-name selectors, hCaptcha submit-gate handoff) and `lever/04` (upload staging = `resumeStorageId` + chip).

## New deltas (this run)

- **Parse-prefill URL scheme drift:** resume parse prefill adds bare `http://` to LinkedIn/GitHub scraped from the resume text (resume stores them scheme-less). After upload, re-set `urls[LinkedIn]`/`urls[GitHub]` to the canonical `https://www.…` forms from the application context; Portfolio arrives EMPTY (parse misses the resume's website field) — fill it.
- **EEO disability signature REVEAL:** `eeo[disabilitySignature]` + `eeo[disabilitySignatureDate]` render hidden (`offsetParent` null) and become VISIBLE + required ONLY after `eeo[disability]` is answered (any option, incl. "I do not want to answer "). Fill after answering: legal name + MM/DD/YYYY (today). Form note confirms "only required if you filled out Disability status".
- **`eeo[veteran]` value is "I am not a Protected Veteran"** (option values differ from the bank's phrasing — enumerate options before setting). `eeo[race]` = radios incl. exact value `Decline to self-identify`. Selects bind via native `el.value` + change dispatch (classic server-rendered form, no React state gap).
- **Custom question cards:** hidden `cards[<uuid>][baseTemplate]` input JSON `.text` = card TITLE only; the actual sub-questions (Yes/No prompts + essay prompt) render as plain text above each `cards[<uuid>][fieldN]` — extract via ancestor-walk on the field's DOM (the baseTemplate does NOT carry them).
- **MCP typed tools bind clean on Lever classic forms:** `click({selector:'input[name="cards[<uuid>][field0]"][value="Yes"]'})` for radios, `type({selector, text, clear:true})` for inputs/textareas; `.checked`/`.value` readbacks are ground truth (native elements, no store gap). Location: parse sets BOTH the visible input AND hidden `#selected-location` JSON — no typeahead interaction needed when the parse hit is correct.
- **Comp field:** "Desired Pay" card = free-text plain input, plain number (155000 anchored inside this board's $135–165k upper half per lane brief — brief overrides the bank default when a posting band is stated).
- **hCaptcha standard widget confirmed on this board** (differs from Rippling's dormant chunk): sitekey div + `newassets.hcaptcha.com` iframe present, `h-captcha-response` token EMPTY, widget rect renders 0-height until interaction. Submit POST validates the token → CAPTCHA-PARK per §5; Lever guest apply keeps NO server-side draft → tab stays open at park (SUPER+C scratchpad), watchdog auto-resumes on solve.
- Working entry when the session's pinned binding died on a sibling's dead tab: `tab_new` fresh, never re-bind to a stale target (`tab_gone` error names the runbook).

## Proven vs failed (this run)

**Worked:** upload-first → parse-prefill → correction pass → readback sweep; native select value+change; radio trusted clicks via bracket-value selectors; essay exact-match verify (797/797) after humanize+ai-check gate (Human 1/27).

**Failed / avoid:** none new — `baseTemplate` JSON does not carry sub-question text (parse-err trap if you expect it to).

## Re-fill deltas (patchright surface, this cycle PM — <tracker-row> surface-switched to patchright + real Chrome after 3 Helium submit failures)

- **patchright `browser_type` `clear:true` APPENDS on parse-prefilled inputs** — phone/LinkedIn/GitHub ended up `parsedValue+typedValue` concatenated, and the tool's built-in verify still reported `verified:true`. Never trust type-verify on prefilled fields: readback after ANY type on a parse-prefilled input, repair via JS setter (`el.focus(); el.value=…; dispatch input+change; el.blur()`). Types into EMPTY inputs (address, pay, portfolio, essay, signature) landed exact — the bug only bites where parse text already sits.
- **patchright `browser_evaluate` must return a JSON STRING** — raw object returns fail the MCP result schema (server -32602 "Invalid tools/call result"). `JSON.stringify` inside the page. NodeList has no `.find` — `Array.from` first.
- **Fresh-session recipe:** `browser_close` fully clears a wedged sibling lane's session (`running:false` verified); `browser_start({channel:"chrome", userDataDir:"~/.config/patchright-fills"})` relaunches the persistent fills profile. All lever/05 doctrine held on patchright: upload staging (`resumeStorageId` fresh + chip), EEO disability signature reveal, veteran option value `"I am not a Protected Veteran"`, disability option value carries trailing space (pick by trimmed text), location backing JSON, native select/radio binds, hCaptcha 0-height pre-interaction + empty token at park.
- **Full-page screenshot line-merge artifact:** at full-page scale the 4-option eligibility radio group reads "● Yes, I require a work visa" (options 1+2 visually merged — looks like the WRONG answer is picked). Disambiguate required radio gates with `scrollIntoView` + viewport screenshot (`fullPage:false, scale:"device"`); native radio `.checked`+`.value` readback (index 0, "Yes") was correct all along.
- **Essay archive gap:** the archived 797-char gated text is NOT in this snippet or the row notes (metadata only). Re-fill re-composed from the same the approved facts, ran REAL humanize + ai-check gates (Human 1/27), 764 chars, entered verbatim, committed length exact. Archive the final text here next time so re-fills don't re-gate.
