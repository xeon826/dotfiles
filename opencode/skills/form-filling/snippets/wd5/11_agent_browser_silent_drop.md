# wd5 via agent-browser MCP — silent-drop doctrine + recipes (mtb.wd5 <req-id>, this cycle)

Era: agent-browser MCP attached to real Helium (env-CDP attach; wizard tab held via
`tab_switch({tab:"t3"})`). All refs regenerate every render — always re-snapshot.

## THE DOCTRINE: MCP `fill` (synthetic events) writes DOM but does NOT bind Workday state

- `agent_browser_fill` on wd5 inputs reads back correct in the DOM **and still silently
  vanishes at Save**. First My Experience save kept only 1 of 9 rows (the one whose fields
  got trusted keystrokes); rows filled via MCP fill were absent from the NEXT render — not
  hidden, GONE. Symptom-free: no error banner, save "succeeds".
- **Only TRUSTED keystrokes bind and persist:**
  - Text: `click` field → `press Control+a` → `agent_browser_type({text})`.
  - MM/YYYY date segments: `click` the MM child segment → `press` digits; repeat for YYYY.
    (MCP fill on the spinbutton partially binds: end pair took, start pair turned 2019→2012.
    A wrong-segment click can SWAP start/end years — fix via value-matched refs.)
- **Per-save touch-all-rows rule:** each successful save keeps only rows that received
  fresh trusted input in the CURRENT form session. Server-rendered untouched rows —
  including Workday's own parse-provided rows — silently drop. After any Back-render
  re-entry, re-TYPE title/company + re-press date segments on EVERY surviving row before
  Save, or they vanish.
- A failed save ("Errors Found", e.g. a stray empty Website URL row) additionally corrupts
  already-touched row state — delete the offending row, then re-touch everything.
- Parse garbage rows: match junk by COMPANY too, not just title (an ACE row with empty Job
  Title dodged a title-only matcher).

## Verification truth chain

1. Save → **Back render** → count `Work Experience N` headings / row content via
   `eval` over `document.body.innerText` (textContent regex is the reliable read;
   label.closest() innerText region queries were flaky).
2. Forward **Review render is the only truth** — verify ALL keys there (employers, edu,
   websites, resume chip filename, every screener answer, contact block) before handoff.
   A textContent eval checklist (24/24 keys) caught the silent drop AND proved the fix.

## Sticky footer + covered clicks

- Sticky footer `div.css-6zr5c` covers bottom-of-page controls (Save, last Add). Wrap
  every click in a retry-on-"covered" helper: on "covered by …" error → `scroll 400`
  → retry, ×4 max.
- Session binding DRIFTS to the session's own `about:blank#opencode` tab mid-fill —
  interactions then no-op against a blank page (snapshot returns "(no interactive
  elements)"). GUARD every batch: `get_url` → if not on `*.myworkdayjobs.com` →
  `tab_switch({tab:"<wizard tab id>"})`.

## File upload (MCP has NO upload tool — use the CLI)

```bash
export AGENT_BROWSER_CDP=$(curl -s http://127.0.0.1:9222/json/version | jq -r .webSocketDebuggerUrl)
agent-browser upload "input[data-automation-id=file-upload-input-ref]" /path/resume.pdf --json
```

- CLI `tab switch` syntax differs (`tab <id>`-style; errored) — but upload targets the
  already-active tab fine. Verify: chip `filename | size | Successfully Uploaded!` AND
  `button[data-automation-id=delete-file]` count == 1 (nested-text matches overcount —
  the delete-button count is authoritative). Parse takes ~6s, then advances.

## 2-level "How Did You Hear About Us" multiselect (new widget)

- Textbox + "N items selected". Level 1 categories (Job Sites, Career Websites, …) do NOT
  create tokens — clicking DRILLS INTO a sub-list (Indeed, LinkedIn, …). Click the exact
  sub-option ref → token lands ("1 item selected, Indeed" + chip).
- Typed-then-failed text leaves stray input: clear via click field → `Control+a` →
  `Backspace` (MCP `fill('')` can't clear it). Re-snapshot before every click (fresh refs).

## Screener/disclosure notes (mtb tenant)

- Question text absent from AX tree — extract via eval over
  `[data-automation-id^="formField-"]` richText.
- "Alerts Found" = ignorable parse warnings; "Errors Found" = real validation gate.
- Ethnicity widget is two-level: race listbox + separate "Hispanic or Latino?" sub-button.
- Veteran options here: "I AM NOT A VETERAN" (not "not a protected veteran" wording).
- T&C consent checkbox unhides the EEO section on this tenant; no disability/orientation
  section appeared.

## Account creation (per-tenant, delivered-mail hazard)

- Verification = activation LINK (24h expiry) from `mtb@otp.workday.com`, no code.
- privateemail.com (Namecheap) graylisted Workday mail past 20 min / 3 sends — mail never
  arrived. Gmail delivered in ~7 seconds. **Use the gmail address for wd5 account
  creation**, or pre-warm by checking deliverability first.
- Bitwarden autofill-menu iframes cover the Create button: first click no-ops → press
  Escape (does NOT dismiss the Bitwarden bar; it dismisses autofill menu) → click again.
  Never save creds via the bit-notification-bar — vault via MCP only.
