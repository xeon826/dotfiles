# Greenhouse <employer-board-slug> — remix-css full re-fill + EEO coupling loop (proven ×2, this cycle)

Board: job-boards.greenhouse.io/<employer-board-slug>/jobs/<id> — remix-css react-select UI on the
classic board URL (discriminator: `INPUT.select__input` inside `.select__control`
ancestors; native selects absent). Same driver as snippet 21 (trusted MCP click opens
the menu; commit via the OPTION's own `__reactProps$.onClick()`; verify via
`.select__single-value` walk). Proven twice on this board in one session — second pass
was a full from-scratch re-fill after a server restart, ~4 min.

## EEO coupling loop (NEW — <employer-board-slug> "Are you Hispanic/Latino?" + "Please identify your race")

The two fields are linked; the answer bank's combo (Hispanic=No + Race=Decline) is
MUTUALLY EXCLUSIVE in GH's model:

1. `hispanic=No` → race select MOUNTS (empty, placeholder "Select...").
2. `race=Decline` → store race=<decline value>, race input UNMOUNTS, and the hispanic
   control's display morphs to "Decline To Self Identify" (designed echo — snippet 21
   saw this; here it CONFIRMED on a hispanic=No answer, i.e. the echo OVERWRITES the
   display of a previously-answered "No").
3. Re-committing `hispanic=No` → display restores "No" BUT the store race value CLEARS
   ("") and the race select RE-MOUNTS empty. Loop closes.

Doctrine: ≤2 attempts on the coupling, then pick the stable end-state and flag.
Chosen here: hispanic=No + race left unanswered (race is voluntary, store race="")
— non-answer achieves the same non-disclosure as Decline without sacrificing the
explicit banked Hispanic=No. Alternative end-state (race=Decline + hispanic echo
Decline) costs the banked value. Josh decides at Review; one click flips it.

## Other learnings (this board)

- `#country` select = 244 dial-code options, exact text "United States +1"; committed
  display renders singleValue "+1" (not the country name).
- Phone ITI = new inline-dropdown intl-tel-input: NO `.iti__selected-flag` element;
  read state via `.iti__selected-country` **aria-label**
  ("Change country, selected United States (+1)"; textContent is empty). The dial code
  follows the `#country` select commit — re-check ITI only after country is committed.
- veteran_status option VALUES: `{1:"I am not a protected veteran", 2:"I identify as
  one or more of the classifications of a protected veteran", 3:"I don't wish to
  answer"}` — store "1" = not-a-veteran (re-confirms snippet 21 §3b: commit by LABEL,
  verify store value against the fiber value→label map, never by display index).
- BrightHire interview-recording consent question (required, options Yes/No): NEVER
  select Yes on the user's behalf — that fabricates recording consent. Select No +
  flag for review. (Not in the answer bank; privacy posture consistent.)
- Answers-store DFS (≥3 own-key predicate) is FLAKY post-re-render: same roots return
  STORENOTFOUND on later walks (fiber re-keying). When it misses, fall back to
  single-value displays + full-page screenshot as proof; don't burn rounds re-scanning.
- MCP fill on plain inputs commits first try (7/7); trusted MCP click on the input id
  remains the reliable react-select menu-open; blur after every pick (open menu covers
  the next field's clicks).
- Uploads: `agent_browser_upload` on `#resume` / `#cover_letter` (uploaded:1 each);
  staging proof = `.file-upload__filename` chips + 2× POST `grnhse-prod-jben-us-east-1
  .s3.amazonaws.com` → 201; store gains resume/resume_text/cover_letter/cover_letter_text
  object keys (18-23 keys total).

## Third pass (this cycle ~10:27 ET): submission confirmed on this board

Full fill + submit completed after the two server-restart-killed passes above:
- **No email-code gate on <employer> submit** (unlike Honeycomb, snippet 21 §3b) — trusted
  submit click → direct SPA nav to `/confirmation?v=…`, title "Thank you for
  applying", body "Your application has been received." No 428.
- **Store file-keys vs staging proof:** `cover_letter`/`cover_letter_text` NEVER
  landed in the answers store (16 keys stable, resume/resume_text present) while
  the chip rendered, the file input MORPHED AWAY, and 2× S3 POST returned 201 —
  submission carried the letter anyway. Chips + input-morph + S3 201 remain the
  authoritative staging proof; don't hold submit for the store key.
- **Store DFS can throw cross-origin SecurityError** (frame proxies in the fiber
  graph) — wrap `Object.keys(node)` and child reads in try/catch or the whole
  scan dies (hardened version ran clean). DFS also matched a wrong numeric-key
  memo object once when the `question_*` predicate was loosened — keep the
  strict predicate.
- Submit mechanics: batch-argv trail dead (→ `common/03` failure note);
  elementFromPoint pre-check + trusted MCP click sufficed.

## Server-restart mid-fill (recovery path, proven)

OpenCode server died between fill and verification: the agent-browser namespace VANISHES
from the Code Mode catalog (system-update lists it as unavailable — do not call it).
The fresh server spawn re-runs mcp-fills.zsh → attach-if-live; the fills Helium had been
relaunched → the <employer> tab was LOST (GH keeps no draft) → full re-fill on a fresh page.
Recovery sequence: (1) curl 127.0.0.1:9223/json/version + /json (instance alive, tab
inventory — do NOT fill via curl; read-only diagnosis only), pgrep bundled-CFT check;
(2) after the namespace returns, `tab_list` → `tab_new <url>#opencode` → **re-bind
`tab_switch({tab:"tN"})` — the first switch after tab_new landed on about:blank; re-run
the switch, then verify BOTH `get url` AND in-eval `location.href`** before any input.
