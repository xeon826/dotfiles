# gd_vj review-direct variant (this cycle, <tracker-row> <employer> — parked at review, fills-Helium agent-browser MCP)

Apply chain: GD search → listing (jl in URL == digest partner id — identity check) → JD text diff vs row description → Easy Apply JS click → IN-TAB nav.

## New shape: review-direct entry (no questions, no EEO)

- Easy Apply on a posting with NO employer screeners and NO EEO config lands DIRECTLY at `/form/review-module` — no resume-selection, no questions pages, no demographic. Flow = resume → review. Continue-from-resume-selection also routes straight back to review. The years/salary/start/how-heard answer bank has NO fields to land in — nothing to fill, never fabricate.
- Review = 3 sections only: Contact information / Resume / Supporting documents (with Add — letter slot PRESENT, <employer> shape).

## Resume swap via the review Edit path (re-entry variant of 03's recipe)

- Review iframe has multiple "Edit" buttons (Contact=0, Resume=1) — map by section header walk, not blind index. Edit navigates the TOP doc to `/form/resume-selection-module/resume-selection` (<employer> precedent re-proven).
- Carryover under IDENTICAL canonical filename (`Canonical-Resume.pdf`) caught by render title signature (stale "SENIOR AGENTIC FULL- STACK ENGINEER" vs staged "SENIOR FULL-STACK SOFTWARE ENGINEER"). Swap: click visible "Resume options" → hidden `input[type=file]` already wired → `agent_browser_upload({selector:'input[type=file]', files:[staged]})` DIRECTLY (never the "Upload a different file" button — native chooser). Proof = "Uploaded just now" + new signature render + stale signature absent; `input.files` readback 0 post-parse = known lie. Single radio re-checked in place (module re-renders the file under the same radio id).

## Cover letter (additional-documents module)

- Review "Add" → top-doc nav to `/form/resume-module/additional-documents`: "Write a cover letter" radio PRE-CHECKED, empty `textarea[placeholder="Type a cover letter"]` (0/4000), hidden file input for additional docs, Continue.
- Byte-exact verbatim paste: extract the canonical letter via `sed -n | base64 -w0` from the shell, `atob()` + strip trailing newline in Code Mode, MCP `type` clear:true — avoids quote-char drift between file bytes and read-rendered text. Verify: ta.value.length == counter == expected, startsWith/endsWith anchors, no literal `\n`.
- Continue → letter renders under Supporting documents on the review (header + body probe).

## Park state

- `g-recaptcha-response` textarea on additional-documents (hidden, token ALREADY populated ~2.5KB) = invisible Enterprise solved in background; NO v2 checkbox at Submit; Submit renders ENABLED immediately at park (no 30-60s auto-enable wait, unlike <employer>).
- Zero consent checkboxes anywhere (top doc + iframe). Contact email = Indeed account email behind fraud-mask (3rd proof); City, state = profile value ("<home-city-state>"), bank city answer not in flow — review-flag both.

## this cycle <employer> deltas (<tracker-row>, parked at review — shape re-proven + deltas)

- Review-direct entry via NEW TAB this run (Easy Apply spawned a tab at `/form/review-module`, title `applybyapplyablejobid` — poll tab list + re-bind either way; in-tab nav is not the only door).
- Stale carryover on this shape RE-PROVEN (2nd): pre-attached file carried "SENIOR FULL STACK ENGINEER" + master-era skills order under the identical `Canonical-Resume.pdf` name, radio label "Uploaded today" (sibling lane's same-day upload — timestamp proves nothing, render signature is the identity check). Swap via review "Edit resume" (aria-label) → hidden-input upload → "Uploaded just now" + new render signature on the forward review render.
- Letter paste: JSON-transport lines-array → in-page `JSON.parse` → `join(String.fromCharCode(10))` → HTMLTextAreaElement prototype setter + input/change/blur held byte-exact (1338/1338, 13 NL, counter match, 10s settle-reverify stable) — setter route works alongside 04's base64+MCP-type route; quote-safe for letters containing `"` literals.
- Byte-proof 10th consecutive (163,288 B, sha256 match, in-frame fetch of the Download link).
- Park state identical: Submit enabled-untouched, 1 passive recaptcha frame, zero consent checkboxes, no halt markers applied.
