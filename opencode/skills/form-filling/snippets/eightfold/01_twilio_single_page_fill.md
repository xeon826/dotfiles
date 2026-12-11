# Eightfold (<employer> <employer-board-domain>) — single-page apply, park-at-review

this cycle, <tracker-row> <employer> Staff Software Engineer, <employer> (Eightfold req pid=<posting-id>, board title "Staff Software Engineer, Backend" — JD body carries the real team name; Indeed marketing title differed). parked at review. Fills-Helium via agent-browser MCP.

## Surface resolution

- `<employer-careers-domain>` is NXDOMAIN — the real host is `<employer-board-domain>`, CNAME → `<employer>.eightfold.ai`. Resolve ATS by DNS when the guessed careers host doesn't answer.
- Real navigation path: careers root → `?query=` search (results render ASYNC — first readback can be empty, re-eval after settle) → job page → Apply Now (`a` href `/careers/apply?pid=<id>`; JS click works).
- Apply opens the WHOLE form on one page: Resume / Contact Information / Position Specific Questions / Voluntary Self-Identification. **No login wall, no review step** — park = filled form + Submit enabled-but-unclicked, browser stays alive.

## Working recipes

- Text fields: `agent_browser_fill({selector:'#Id', text, clear:true})` binds React natively; readback via `document.getElementById(id).value`.
- Comboboxes (country code / country / state): `role=combobox` input + `aria-controls=list-N`. Trusted click to focus → `agent_browser_type` filter text → **listbox mounts ASYNC** (first readback: `aria-expanded=false`, 0 options; re-eval after a beat) → single filtered `[role=option]` → trusted MCP click on the option id → verify `value` + `aria-invalid=false` + collapsed. **A trusted option click can be LOST to a re-render** (State field: click ok, value empty, invalid=true) — recovery: settled eval finds the option by exact text and sets `data-agent-tag`, then trusted click on `[data-agent-tag=…]` fresh in the same render — bound first try.
- Native radios/checkboxes: plain `el.click()` inside eval binds and persists (verified across re-renders).
- Resume upload: MCP `upload({selector:'input[type=file]', files:[…]})` on the hidden input (accept .pdf,.doc,.docx,.txt) — NEVER click the "Select file" dropzone button. Staging proof = body text "File upload completed successfully" + filename chip + Replace button; `input.files` reads 0 post-commit (framework clears — chip is authoritative).

## Traps

- **Data Privacy Agreement modal (Cancel / I Agree) sits over the form on first paint** — the Eightfold "Candidate Privacy dialog on first apply click". It hides the upload flow: the resume staged BEHIND it shows "Upload is in progress / Almost there…" until dismissed, then completes. Dismiss with I Agree (required to proceed), re-inventory after.
- **Text-matching a visible "I Agree" button can hit the WRONG dialog's button** — the upload-confirm button (`data-test-id="confirm-upload-resume"`) also reads "I Agree". Tag by `data-test-id` / position inside the dialog container, not by visible text alone.
- **"Save my answers for future applications" checkbox can flip itself CHECKED across re-renders** (id churns qzujr77 → bgvqdmc) without any click — re-verify at park and restore unchecked (not sanctioned by default).
- **Conditional required State field mounts after Country=United States** — re-inventory after every combobox commit (the earlier inventory had 47 inputs, post-commit re-scan caught State).
- Left-step-nav progress dots (Resume/Contact/Position Specific) highlight on scroll position, not completion — not a state signal.

## Form shape (<employer>, this cycle)

Contact: email / first / last / country-code combobox / phone / country combobox / state combobox (conditional) / city. Questions: LinkedIn Profile URL (optional text); "How did you hear about <employer>?" checkbox grid (9 options, req ≥1); 3 Yes/No radios (work-auth US = Yes value 1, sponsorship = No value 0, citizen/resident of Cuba/Iran/NK/Syria/Crimea = No value 0); 2 required Acknowledge checkboxes (Applicant Privacy Policy, Candidate AI Responsible Use Policy). EEO: gender (Male), race ("I don't wish to answer"), veteran ("I am not a protected veteran" = the plain not-veteran truth), sexual orientation ("I don't wish to answer"). **NO salary field, NO years-of-experience field, NO degree question, NO essays/textareas, NO cover-letter slot, NO felony screener.** Resume upload is the only attachment; no resume-parse section renders (parsed-content gate N/A — PDF carries work history).
