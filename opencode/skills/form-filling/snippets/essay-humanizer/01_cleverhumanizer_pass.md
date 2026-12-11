# essay-humanizer/01 — cleverhumanizer.ai essay pass (PATCHRIGHT surface)

this cycle. Final-step essay humanizer: the ai-check-passed humanize draft goes through
https://cleverhumanizer.ai/ and the result is the submitted text. Free, no login, no captcha
observed, 3,000 words/request cap. Style: **Normal** (default). Operator rule: **patchright MCP
ONLY** — headed real Chrome, profile `~/.config/patchright-fills`. NEVER headless agent-browser:
their ToS names "automated traffic that harms the service" as grounds for widget/feature
disablement, and Josh ruled the stealth surface is the condition of using the site. (The this cycle
DOM proof run was a single headless smoke test — research only; production never uses it.)

## Flow contract (operator.md item 9)

1. Input = the humanize draft that already passed ai-check (ai-check gates the draft; this pass is
   NOT re-gated — Josh decision this cycle).
2. Input must be **PII-free**: no name, email, phone, LinkedIn, or other identity literals.
   Work-history content is fine. Pre-paste check is mandatory.
3. Output is submitted **verbatim — ZERO autonomous edits beyond surgical fixes (Josh,
   this cycle, extended after the E1 catch)**. **Never run ai-check on this output** — its
   calibration domain is humanize-skill output from the same repo only; ZeroGPT is Josh's
   acceptance test for cleverhumanizer output (he checked the this cycle <employer> outputs:
   0% AI detected). Review gate: **diff the output against the humanize draft (the draft is the
   semantic ground truth) and surgically correct distortions in place wherever a clean fix
   exists** — mechanical defects (tense errors, curly quotes, semicolons, British spellings)
   AND meaning damage (negative self-remarks / failure-confession framing, attribution drift,
   meaning inversions, dropped named entities), repaired by minimal rewording toward the draft's
   meaning. Stop-and-report ONLY when no clean surgical fix exists (proceed / fall-back /
   re-run call).

## DOM contract (proven this cycle smoke test)

- **Input**: `document.querySelector('[contenteditable]')` — the ONLY contenteditable on the page.
  Plain keystroke `type` DROPS here (same focus doctrine as fills). Working path: focus it, then
  insert text — on patchright: `browser_click` the editable, then `browser_type` (trusted Playwright
  input; the agent-browser `keyboard inserttext` proof was the headless analog).
- **First-visit dialog**: an "OK, got it!" button may sit over the page — dismiss before interacting.
- **Style buttons**: `button "Normal"` (default) / `button "Clear & Structured"`.
- **Humanize button**: `[disabled]` until the input has text — its disabled state is the
  input-landed probe (`len > 0 && !disabled`).
- **Completion signal**: the `Copy Text` button's `.disabled` flips false. Poll every ~5 s
  (~5 s end-to-end for a 236-char input; the loader shows a live ETA — scale expectations with
  essay length).
- **Output**: `.text-box.ql-editor.quillOutput` → read `.innerText` (contains `diff-added`/
  `diff-removed` spans + a "Show changes" toggle; innerText reads clean text).
- **Variant bar**: `.variant-bar[role=tablist]` exists — check for result tabs before copying;
  the first shown variant may not be the only one.

## Patchright notes

- `browser_evaluate` runs in an isolated world and returns PARSED OBJECTS (guard
  `typeof r === 'string' ? JSON.parse(r) : r`); no fiber access needed here — everything is plain
  DOM. Split async flows into separate evaluates (no timers in Code Mode).
- Probe pattern: one evaluate returns
  `{len: editable.innerText.length, humanizeDisabled, copyDisabled, output: quillOutput?.innerText}`.
- Close the instance between sessions (`browser_close`) — profile and auth persist.

## Gotchas (observed, not speculation)

- **Entity-dense technical essays: systematic mangle (this cycle <employer> run, 4 essays ×
  2 variants = 0/8 clean under the old strict gate)**: dropped named entities entirely (E1 lost
  "<employer>", E3 lost "<employer> AI"), attribution inversions ("the product",
  "developed by me and my agents" — it's sole-engineer work), meaning inversions, British
  spellings ("specialised", "Whilst", "behaviour"), tense errors ("I progress features"),
  curly quotes, semicolon lists. Worst class seen: consequence framing flipped into a first-person
  failure confession ("a feature failure meant a dead kiosk in a store..." → "I was involved with
  a feature which led to a non-working retail market kiosk and also to failed payments") — the
  surgical fix restored the draft's quality-bar framing and the entity. Josh's ZeroGPT check on
  the outputs: **0% AI detected** — outputs are usable once defects are surgically fixed;
  irreparable factual damage is what disqualifies a variant. Best-pick variant is NOT safer
  than V2.
- **British spelling emission**: "passionate about leveraging cutting-edge technologies" came back
  as "very enthusiastic about **utilising** new technology". US apps → spelling check is part of
  the review gate.
- **Compression**: a 3-sentence sample returned as 2 flatter sentences; specific details dropped.
  Long essays: verify every metric/named example survived; consider feeding paragraph-sized chunks
  to limit damage (each chunk still ≤3,000 words).
- Their "API" nav link = embeddable **widgets** only. REST API (`POST /v1/detect`, `POST
  /v1/humanize`) is waitlist-only as of this cycle — Josh joined. When it opens, REPLACE this
  browser recipe with the direct call.
