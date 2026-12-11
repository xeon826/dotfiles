# GH employer-board pivot + remix re-proof (<employer>)

**Surface:** agent-browser MCP on fills-Helium. Proven this cycle <employer> GH form, <tracker-row>, parked at
Review (Submit enabled-unclicked). One-pass lane, zero failed paths — every recipe from the existing
ledger (<tracker-row> / <tracker-row> / <tracker-row>) worked first-try.

## Employer-board discovery chain (GD Easy Apply = Indeed mirror → direct ATS)

GD `easyApply` button opened smartapply.indeed.com in a NEW tab (check `tab list` immediately after
click; close the stray tab — nothing entered). Pivot:

1. `firecrawl_search '<employer> "Senior JavaScript Engineer" careers apply'` → hit
   `<employer-domain>/careers/apply/<posting-id>` (employer careers page, WP wrapper).
2. Live-open the careers page → GH board embed iframe: `job-boards.greenhouse.io/embed/job_board?for=<employer>`.
3. Free boards-api resolves the gh_jid (no firecrawl credits, doubles as liveness proof):
   `GET boards-api.greenhouse.io/v1/boards/<employer>/jobs` → id <posting-id> — **the id EQUALS the
   careers-page apply-URL slug** (`/careers/apply/<posting-id>`), so either source alone suffices.
4. Standalone top-level form: `job-boards.greenhouse.io/embed/job_app?token=<jid>&for=<board>#opencode`.

## Board shape (remix-css on the standalone classic embed)

- ALL selects = react-select (`select__input-container remix-css-19bb58m`, `role=combobox`);
  the unnamed `required` inputs between fields are the valueless remix requiredInput companions —
  never fill them.
- Trusted option-id click ladder 9/9 first-try: country (244 dial codes, `react-select-country-option-0`
  "United States +1" renders "+1"), location typeahead (type-to-filter "<home-city>" → FL option-1
  vs PA option-3 decoy, exact-full-text pick), sponsorship/debarred/clearance Yes-No pairs, gender
  (Male/…/Decline), hispanic (Yes/No/Decline), veteran ("I am not a protected veteran").
- ITI phone `iti--inline-dropdown`: raw digits via MCP type → renders "<phone-formatted>"; verify
  `.iti__selected-country` aria-label POST-init only.
- Files: hidden `input#resume`/`#cover_letter` (accept pdf/doc/docx/txt/rtf), buttons Attach /
  Dropbox / "Enter manually" (`data-testid="cover_letter-text"` → textarea `#cover_letter_text`).
  MCP upload on the input; input MORPHS AWAY post-upload — chip `.file-upload__filename` is the
  staging proof. Letter paste = b64 + textarea prototype setter + input/change, exact-length verify
  (1786/1786 byte-equal).
- Race select MOUNTS LATE (after gender+hispanic commits), label "Please identify your race*" —
  ×6 board confirmation. Left blank per EEO-blank rule; coupling loop (Decline → unmount + hispanic
  echo) not exercised this lane.
- "Autofill my application" button present — untouched (parse-autofill, bank-conflict risk).
- NO comp / years / how-heard fields. reCAPTCHA = invisible badge only (`.grecaptcha-badge`,
  no visible widget, no `[data-sitekey]` divs).
- Submit "Submit application" `disabled:false` + `pe:auto` + 0 halt markers at park; GH embed keeps
  NO server draft → parked tab must stay alive until Josh's Submit.

## Rewalk deltas (this cycle, restart-recovery; walk 3 = 02:33 ET)

- **Country option-id shift race (NEW failure mode):** trusted id-click on
  `react-select-country-option-0` (read as "United States +1") committed **Afghanistan (+93)** —
  the option list re-sorted between the read eval and the click (US-pinned → alphabetical), and the
  id then belonged to a different option; ITI echoed Afghanistan. **Prevention (standing recipe):
  filter-first** — type-to-filter "United States" + trusted ArrowDown collapses the menu to exactly
  one option, id-click commits clean first-try (proven ×3 across both boards' walks). Never id-click
  into an unfiltered multi-option menu; verify-after-every-commit is the catch (it caught this
  immediately).
- Type alone leaves react-select menus closed (menu-death class) — type + trusted **ArrowDown**
  mounts them (filter applied) — re-proven on country + location ×2 walks.
- **Fills-Helium silent death (2nd the same session, ~02:28 ET):** process exit, no OOM in kernel log,
  no crashpad dumps. Killed the walk-2 park (t11), the 867 mid-fill tab, and the other lanes' parked
  tabs (687/791). Recovery: relaunch per mcp-fills.zsh spec (nohup+disown) → `opencode reload`
  (stale-ws doctrine) → MCP re-verified. Park liveness is not durable — re-check at handoff.
- Walk 3 re-fill identical to walk 1/2 values; letter sha256 round-trip gate (1786/1786) repeated.
