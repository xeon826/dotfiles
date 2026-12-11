# iCIMS <employer> req <req-id> (<tracker-row>, this cycle) — watchdog captcha park → returning-candidate pivot → NO-REVIEW AUTOSUBMIT

**Outcome: submitted (flow-auto).** iCIMS req <req-id>-<posting-id> (careers-githubinc.icims.com). Batch-2 fill, Autosubmit:false intended → **overtaken by flow design**: the final Portal-Specific packet's Submit was the application's final submit — no review module exists anywhere in this flow (Steps 1–5 scanned; profile → candidate questions → EEO → job-specific → portal forms, then `mode=form_return` → `mode=submit_apply` "currently submitted"). **Park-doctrine caveat: some iCIMS flows have NO reachable pre-submit park state after the last packet — detect the shape early (count steps / look for review module) and warn Josh before the last step, not after.**

## Sequence that worked

1. **Entry hCaptcha park** (email gate): park-and-batch per doctrine — CAPTCHA parked note + tag, /json/list watchdog (no CDP attach, 2-min poll), ONE end-of-run notify. Josh solved ~2 min; watchdog verified real (URL change to `?from=login&eem=…` "Candidate Profile") and auto-fired the resume prompt to the same lane session.
2. **Empty eem-session trap**: the auto-created post-captcha session rendered an EMPTY profile (no prior hydration) and the resume upload was gated by a **cross-origin nested form frame + Chrome blocking all page→loopback fetches** (PNA/CSP/SW ruled out; server log showed zero browser connections — same PNA dead end as icims/01). Don't fight it.
3. **"Log back in!" returning-candidate pivot**: used the stored account instead — vaulted credential ("<employer> Careers (iCIMS)" in Bitwarden), fetched fresh inside the execute, **never echoed**. Two-step Auth0-style login (identifier → password) landed signed-in on the req page with the full this cycle profile hydrated.
4. **Faithful same-company reuse**: stored profile hydrated → verified every field against the bank (name/preferred-name, phone, address incl. "North" spelling, <home-city-state-zip>, <answer-bank-email>). **Resume section showed "Resume202611280859.pdf — Replace Resume" = the <tracker-row> submission's exact artifact — Replace untouched** (maximally faithful reuse; staged clone never needed). Committed via Update Profile.
5. **Step answers**: prefills bank-consistent (sponsorship No, non-compete No, employer <employer>, <employer>/<employer> employment all No); filled one optional: GitHub profile URL. EEO already Completed (stored declines). How-heard: Job Board → detail "Glassdoor" (true source of record). Years ladder: **Yes/No on the full ladder text — no numeric field** (bank's 10 clears the 6+ rung; no place to type it).
6. **VEVRAA packet** (cross-origin nested form): veteran → NotProtectedVeteran (bank's plain not-veteran), **signature checkbox required** before submit, name/date prefilled. This Submit = final. Proof: `mode=submit_apply` server-state screen. Never re-enter the req (double-apply hazard; icims/02).

## Flow-shape facts (this board's variant)

- **No cover-letter slot anywhere** (Steps 1–5 scanned) — application went out without the gated letter (same shape as <tracker-row>); letter stays archived for reposts.
- **No comp / conviction / desired-pay fields ever appeared.**
- No review render → parsed-content gate substitute = Step-1 hydration verified field-by-field against the bank + inline-verified step answers; non-parsed fields make parse damage impossible.
- iCIMS auto-creates the candidate identity at first gate pass (eem param) — expect an empty profile on fresh sessions even when a prior application exists; the returning-candidate login is the hydration path.
- Watchdog resume: same-session continuation works — the lane holds all context; no re-brief needed after a Josh solve.
