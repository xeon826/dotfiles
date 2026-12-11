# iCIMS fill ledger — <employer> req <req-id>-35781 (this cycle, agent-browser MCP on fills-Helium)

First iCIMS fill. ATS: `careers-<employer>.icims.com` (iCIMS portal; apply content lives in same-origin
iframe `icims_content_iframe`). Login via `login.icims.com` (Auth0-style universal login).

## VIOLATION record (never repeat)

**Step-3 forward button labeled "Submit" (`input#quesp_form_submit_i`) IS the final submission —
there is NO Review page in this tenant.** Clicking it went straight to `?mode=submit_apply`
("Your application was submitted successfully. You are currently submitted to this job.").
Halt-at-review gate was skipped (agent error — the NQS AppOne "step-3 button IS Submit" lesson
was on file and re-missed). **Doctrine: NEVER click any button labeled Submit without prior
proof a downstream review render exists. Probe the flow shape first (e.g. Finish Later is safe;
or read the form's `stage` hidden field / step markers), and treat "Submit" as final by default.**

## Worked

- **Auth0 universal login** (`login.icims.com/u/login/identifier` → `/u/login/password` →
  `/u/mfa-detect-browser-capabilities` → auto-resolves when no MFA enrolled → redirects back to
  the ATS with `hashed=` param): native-setter + input/change events bind both stages;
  `button[name="action"]` is Continue. Returning-candidate login prefills the entire profile —
  verify, don't refill.
- **iCIMS step wizard**: Step 1 Candidate Profile (`cp_form_submit_i` = "Update Profile"),
  Step 2 Candidate Forms, Step 3 Job Specific Questions (`quesp_form_submit_i` = SUBMIT — see
  violation). Questions are classic server-rendered selects/inputs — native-setter + change
  binds all; read-back verify each.
- **File upload inside the content iframe**: CSS selectors never pierce the iframe
  (`agent_browser_upload` "Element not found" even for visible inputs) — but **a11y snapshot
  refs ARE frame-aware**: snapshot → find the file input (renders as `button "...No file chosen"
  [ref=eNN]`) → `agent_browser_upload { selector: "eNN", files: [...] }` = **uploaded:1**,
  staging proof = `input.files[0]` name+size byte-exact + chip text morph.
- **Dot-in-id selectors** (iCIMS ids like `PortalProfileFields.Resume_File`): `#a.b.c` parses as
  id+classes and never matches — use `input[id="a.b.c"]` (paylocity/21 gotcha, re-proven).
- **Parallel-lane tab-drift fix**: bind-then-eval loses the race constantly with N lanes on one
  daemon (eval follows the daemon ACTIVE tab; observed foreign hits across 6 consecutive
  retries). FIX: pass an isolated **session namespace** (`session: "<name>"`) to every
  agent-browser call — its socket keeps its own active-tab pointer. Guard evals still mandatory
  (`location.host` check inside every mutation script). Caveat: one unattributed bundled-CFT
  flash (~60s, self-exited) appeared around session creation — pgrep after the first
  session-scoped call; it was clean. pgrep was clean on every later check.
- **Guarded atomic eval pattern**: re-bind (tab_switch by targetId) + guard-check + mutate in ONE
  script — the guard window collapses to microseconds. Retry loops (5-8 attempts) handle the
  page-hydration NO_INPUT cases.

## Failed (do not retry)

- **Localhost-fetch file bridge** (serve file on 127.0.0.1, fetch from page): hung 43s → CDP
  Runtime.evaluate timeout. Chrome **Private Network Access** requires a preflight answered with
  `Access-Control-Allow-Origin: *` AND `Access-Control-Allow-Private-Network: true` (+ OPTIONS
  200) — plain `python3 -m http.server` / simple CORS wrapper is NOT enough. Even with CORS
  headers the fetch hung at PNA. Moot when snapshot-ref upload works — go straight to refs.
- `agent_browser_upload` with CSS selector for iframe content — "Element not found" (top-frame
  selector engine; no frame-scoping parameter exists).
- `#PortalProfileFields.Resume_File`-style id selectors anywhere (dot-in-id).
- get_url / eval without re-bind under parallel lanes — reads whichever tab is daemon-active.
