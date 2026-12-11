# Greenhouse <employer> — location typeahead + how-heard re-render trap (this cycle, <tracker-row>, submitted)

Board: job-boards.greenhouse.io/<employer>/jobs/<id> — same remix-css react-select family as
<employer-board-slug> (snippet 21/22 drivers all carried: trusted click opens, option onClick() commits,
`.select__single-value` verify, store DFS with hardened key reads, ITI dial-code country).
New board-family variants seen here:

## Location typeahead (`#candidate-location`, "Location (City)*")

- Recipe: trusted click to focus → MCP `type` (real keystrokes, clear:false) → wait ~2.5s
  for async options → exact-match pick → option `onClick()` commit. Committed state =
  `.select__single-value` shows the full place string while the search input buffer reads
  "" (stale-walk trap — trust the display).
- Store gains `location` (place string), `latitude`/`longitude` (real geocode),
  `country_short_name` ("US") — geocode-in-store mirrors snippet 18's za-field pattern.
- Same-named decoys present ("St. Petersburg, Pennsylvania") — pick EXACT full string.

## how-heard re-render trap (free-text, not a select)

- Field `question_*` "Where did you hear about <employer>?" showed react-select anatomy
  (`aria-expanded="false"`) in the FIRST inventory, then re-rendered into a PLAIN TEXT
  input (`text-input-wrapper` / `input-wrapper--active`) with `aria-expanded=null` and NO
  `__reactProps$` on the control. Four menu-open attempts (trusted click ×2, control fake
  mousedown) all chased a widget that no longer existed. **Diagnose the ancestor chain
  before the menu ladder**: if the chain reads `text-input-wrapper`, it's free text — MCP
  fill and move on. (True-source answer bank: how-heard "Glassdoor" for GD-digest-sourced
  rows.)

## Store shape (22 keys this board — strongest file binding seen)

`cover_letter` + `cover_letter_text` store keys DID land (vs <employer-board-slug> where they never
did — snippet 22). Chips + S3 201 + store keys all present = full triple proof available.

## Variant: state-eligibility screener (<employer>)

Required react-select: "we're only able to hire employees working from … AZ, CA, CO, GA,
IL, KS, KY, MA, MI, MO, NC, NY, OR, TX, WA or WV. Do you live and work in one of these
states?" — FL (Josh) absent while the posting says US Remote. Truthful No committed;
HALT-AND-ASK via the question tool (M&M doctrine) → Josh: submit anywhere. Read the FULL
label text (the labelFor walk truncates at 130 chars — the state list was cut exactly at
the decision point).

## Other

- No salary field on this form (upper-half anchor had nowhere to land — row note says it
  stands for recruiter talks).
- No BrightHire consent question (<employer> had one — board variance).
- 48-minute idle between fill and Josh's answer: form state survived fully (GH keeps no
  server draft but the client state is stable while the tab lives). Re-warm before submit
  (stale recaptcha token) — scroll dwell, fresh tap arm, mark-then-click.
- Transient "covered" abort right after scrollIntoView: smooth-scroll still animating →
  elementFromPoint hits mid-flight geometry. Re-check after the scroll settles before
  concluding an overlay fight.
