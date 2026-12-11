# Ashby on agent-browser MCP fills-Helium (Render this cycle, <tracker-row>, parked at review)

Entry: resolve ATS off-browser first — Glassdoor link-out listings expose only
partner/jobListing interstitial hrefs; the vendor posting API gives the real req:
`GET https://api.ashbyhq.com/posting-api/job-board/<org>?includeCompensation=true`
→ jobs[].id/title/location/jobUrl. Apply URL = `jobs.ashbyhq.com/<org>/<uuid>/application`.

## Working recipe (MCP typed tools, `--input-mode human` session)

- **Text fields**: MCP `type {selector, text, clear:true}` binds Ashby inputs fine;
  readback via eval `.value`. Digit-leading UUID ids → `[id="…"]` (never `#shorthand`).
- **Comboboxes (exact-commit, re-proven ×2: Location + How-heard)**:
  1. MCP `click {selector:'@eN'}` on the combobox → verify `document.activeElement === input`
     (atomic eval). Menu stays closed (expanded=false) — fine, focus is what matters.
  2. MCP `type {selector:'@eN', text:<FULL exact string>, clear:true}` → menu opens,
     options mount ASYNC — read options in a SEPARATE settled eval.
  3. Verify FIRST option `aria-selected=true` (full-string filter auto-highlights it).
  4. MCP `press {selector:'@eN', key:'Enter'}` — param is `key`, NOT `keys`.
     ArrowDown ADVANCES to a decoy (St. Petersburg, PA trap) — Enter only.
  5. Commit proof: `input.value === exact string` + `[role=option]` count 0 + listbox gone.
- **aria-pressed Yes/No buttons**: MCP `click {selector:'@eN'}` binds (trusted CDP mouse).
  Verify `aria-pressed` across ALL buttons via eval. NOTE: `click`/`press` response
  success-flags can read false when the action LANDED — DOM readback is the only proof.
- **Radios**: `closest('label')` resolves EMPTY (hidden wrappers, <employer> trap re-proven).
  Positional picks inside name-groups (verify sizes first: gender 3 / race 8 / veteran 3);
  plain `input.click()` in eval binds; verify `.checked` per group + no stray checks.
  Two "Decline to self-identify" radios (gender idx2 + race idx7) — pick by GROUP, not text.
- **Uploads**: MCP `upload {selector:'input#_systemfield_resume'}` + the cover-letter
  input (UUID id). Staging proof = filename chip + Replace button; `input.files`
  name/size readback also held on this board. Resume chip survives the second upload.
- **Autofill-from-resume section**: separate file input (accepts docs only). SKIP it —
  manual fill is deterministic; autofill parses only name+email anyway (<employer>).

## Failed / never retry

- MCP `type` with Playwright `>> nth=0` selector on the combobox: did NOT focus the
  combobox — text APPENDED into the still-focused prior field (LinkedIn took the
  location string). The focus-fail append trap has a selector-specific variant:
  `>> nth` does not resolve on this MCP. Use snapshot refs (@eN) after a trusted click.
- Typing into a combobox WITHOUT click-first: same append failure.
- Do not trust `response.data.success` on click/press — extract nothing, verify in DOM.

## Board shape (Render "Software Engineer, Build Performance", this cycle posting)

Single-page form, NO Workday-class risk. Fields: Name*, Pronouns, Email*, Phone*,
Location (typeahead), Website, LinkedIn, Resume* (file), Cover Letter (file),
work-auth Yes/No, sponsorship Yes/No, How-heard typeahead, EEO gender/race/veteran
radios. NO salary, NO degree/years, NO essays (the only textarea is hidden
g-recaptcha-response), NO visible captcha widget (reCAPTCHA Enterprise INVISIBLE —
badge only), no consent checkboxes. Submit enabled at park (disabled=false) — leave
untouched. **Ashby keeps NO server-side draft: park keeps the fills browser alive;
close only after Josh's Submit.**
