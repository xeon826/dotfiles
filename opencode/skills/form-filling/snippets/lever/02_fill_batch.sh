# Lever fill batch — agent-browser CLI on the attached session (Helium env route).
# Proven this cycle <employer> #<n> (filled clean; skipped at submit — hCaptcha gate, see ledger).
# Full attach recipe: SKILL.md §1 + Helium attach troubleshooting block.
# zsh gotcha: B="agent-browser --session helium" does NOT word-split — use a function.
export AGENT_BROWSER_CDP="ws://127.0.0.1:<port><ws-path>"   # re-read DevToolsActivePort EVERY session
ab() { agent-browser --session helium "$@"; }

ab fill 'input[name="name"]' '<applicant-legal-name>'
ab fill 'input[name="email"]' '<applicant-email>'
ab fill 'input[name="phone"]' '<applicant-phone>'
ab fill 'input[name="org"]' '<employer>'                # current company = work-history head
ab fill 'input[name="urls[LinkedIn]"]' 'https://linkedin.com/in/<applicant-linkedin-slug>/'
ab fill 'input[name="location"]' '<home-city-state-country>'   # auto-normalizes to "<home-city-state-country>"
ab check 'input[name="cards[<uuid>][field0]"][value="No"]'    # radios: bracketed-name CSS + value attr (see 01 inventory)
ab select 'select[name="eeo[gender]"]' 'Male'                  # race: "Decline to self-identify"; veteran: "I am not a veteran"
ab upload 'input[name="resume"]' "$HOME/Documents/job-search/applications/Resume-<applicant-surname>.pdf"

# Read-back: eval with g(sel) helper dumps values/checked; chips render filename UPPERCASE.
# SUBMIT GATE: hCaptcha (2 iframes + h-captcha-response) must be solved BEFORE the
# submit button will press — Josh could not press Submit with the captcha unsolved
# (this cycle <employer>, skipped → screened_out). Captcha = user handoff (SKILL §5).
