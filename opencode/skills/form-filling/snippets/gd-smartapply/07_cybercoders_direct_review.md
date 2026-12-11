# gd_vj variant — <employer>/CyberCoders direct-to-review (this cycle, <tracker-row>, parked at review)

Glassdoor Easy Apply on a CyberCoders-sourced posting routed to smartapply.indeed.com
`applybyapplyablejobid` IN-TAB (<employer> variant) and landed DIRECT at review-module on
fresh entry — no resume-selection/questions/demographic walk. Contact + resume
auto-staged from the Indeed account library; everything else absent. Third-party
recruiter (CyberCoders) postings can ride Indeed-hosted apply entirely — no
CyberCoders portal involved.

## Flow deltas

- Easy Apply: JS `el.click()` on `button[data-test=easyApply]` (trusted clicks inert),
  same-tab nav, no re-bind — verify by eval `location.href`.
- Fresh entry went straight to review-module (100%). NO screener/EEO/salary/years/
  consent modules AT ALL on this posting — whole flow = contact + resume + letter.
- Same-filename carryover: review Resume render TITLE SIGNATURE caught the stale
  prior-app PDF under identical `Canonical-Resume.pdf` (rendered "FULL STACK SOFTWARE
  ENGINEER" instead of the clone's adjacent title). Dispositive check = title line,
  not filename or "Uploaded N ago" timestamp.
- Swap: review-frame Resume-section Edit (2nd "Edit" link; [0]=Contact) →
  resume-selection → "Resume options" reveal button (adds NOTHING new — the hidden
  `input[type=file]` is already present) → MCP `upload({selector:'input[type=file]',
  files:[lane-private path]})` → in-place replacement ("Uploaded just now" + render
  signature flip) → Continue → "Preparing review" rebuild → re-dump render.
- §3 gate on a render-only surface: local pdftotext canaries (per-employer fills,
  title, skills order) vs review render text. Source-PDF wording quirks (doubled
  words, FastAPI-where-briefing-said-Flask) are NOT parse damage when render==PDF.
- Letter: Supporting documents → Add → "Write a cover letter" radio pre-checked +
  `[data-testid=cover-letter-radio-card-text-area]`; lines-array JSON-inject +
  `String.fromCharCode(10)` join + prototype setter + input event; 1292/1292 exact.
  A HIDDEN sibling textarea carrying a stale 2489-char remnant did NOT bind — the
  forward render is the proof of which letter went in.
- Byte-identity proof re-proven (10th): in-frame `fetch(a.href,{credentials:'include'})`
  + crypto.subtle SHA-256 vs local sha256 — exact match (159,205 B).
- Zero consent checkboxes (frame + top doc); Submit "Submit your application" lives in
  top doc, enabled at park; reCAPTCHA Enterprise badge = submit gate (Josh's click).
- Probe false-alarm lesson: stale-content probe strings must not collide with legit
  resume content ("LLM-free by design" lives in the ever-opencode project description).
- MCP eval wrapper: bare top-level `return` throws "Illegal return statement" —
  always wrap in IIFE `(() => { ... })()`.
- Draft survival: server-committed per module Continue (resume-selection +
  additional-documents); tab kept open at park anyway.
