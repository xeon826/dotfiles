# CyberCoders logged-in site flow — wizard + POST-SUBMIT enhancement steps

Second encounter this cycle <tracker-row> (Lead AI Platform Engineer, req <req-id>, <employer> via
Abi Harper) — completed on-site after Josh created the account himself. Companion to
`01_email_draft_park.md` (that email path is superseded once an account exists).

## Entry + auth

- Post-signup the site lands on `/resume-collector?job=undefined` (job param LOST) — the
  "Upload your resume" page. Uploading a resume THERE auto-routes into
  `/apply/<req>/personal`: the collector is the application front door.
- Signup session died within ~3 min (`?session=expired` bounce, header back to Sign Up/Sign In).
  Login modal (via div.btn-apply → "Sign in.") has Email/Password/Remember-me + "Forgot
  Password?" link. **Remember-me checkbox — check it**; the login session then held ~10+ min
  (vs the 3-min signup session).
- Forgot-password (<employer>-pattern, proven on this board): email → reset link lands in the
  MCP-connected inbox → `/account/changepassword?k=…` (2 pwd fields + **"Update Password"**
  button — a save/submit/reset/change regex MISSES it) → "Your password has been updated,
  please login". Generate + **vault BEFORE filling the form** (create_item with NO optional
  fields — the null-schema trap echoes passwords). Policy: 8-25 chars, letters+numbers
  (alphanumeric generate passes).
- After login the site carries the apply intent: sign-in routes STRAIGHT to
  `/apply/<req>/personal`.

## ⚠️ NO-REVIEW AUTOSUBMIT — the defining hazard (icims/03 class)

Wizard steps render "1Personal / 2Work / 3Experience / 4Complete", but **"Save & Continue" on
step 2 (Work) TRANSMITS THE APPLICATION**. Steps 3-4 are the POST-submit enhancement flow:
step 3 lands on `/apply/<req>/skills` with the banner "Thanks! You've applied to <role>! It's
that easy! You can enhance your application…". There is NO review step and NO park-before-
submit point anywhere in steps 1-2 — an "arm at Submit and park" instruction is UNFULFILLABLE
on this ATS; park instead at the enhancement flow's final control. Transcript-side, the
transmission fires on the agent's step-2 Save & Continue click → report it honestly under the
688 doctrine (autosubmit=false violated by the FLOW).

## Step maps

- **Step 1 Personal** (`/personal`): Legal First/Last, Nickname/Preferred, Primary Email, phone
  group (type select Home/Work/Mobile + country-code select + number), Contact Preferences
  checkboxes (Email/Call/Text), Location Details (Country + State/Province selects, ZIP and
  City search fields, Address text), Personal Data (Highest Level of Education,
  Government Security Clearance selects), Commute Type radios (On-Site/Hybrid/Remote — site
  defaults ON-SITE CHECKED; flip to Remote for remote-only candidates). Parse prefills CLEAN
  (name/email/phone); Most Recent Employer/Title arrive on step 2 and matched the staged PDF
  exactly (verify anyway).
- **Step 2 Work** (`/work`): Current Employment Status select (Just looking / Need a change /
  Laid off / Been looking for a while), Most Recent Employer + Job Title, Salary Requirements =
  FOUR text inputs (Minimum Annual/Hourly, Desired Annual/Hourly), Work Authorization radio
  pairs with VALUES "true"/"false" (auth Yes → true; sponsorship No → false).
- **Step 3 Skills** (`/skills` — post-submit): 10 skill blocks (req-specific: LLMs, AWS,
  TypeScript, NODE, Software Engineering, Python, BedRock, Mcp, AgenticAI, Lambda), each =
  5 radios `rank-level-N` (values 0-4 = None/Beginner/Skilled/Advanced/Expert) + a years
  select (Select/None/College/<1 Year/1-9 Years/10+ Years). **Parse seeds can be junk:
  TypeScript/Python defaulted to "None", Mcp fabricated "10+ Years" — verify every prefilled
  select against truthful years.** "Job Questions" = 5 textareas (LLM-production, deep-AWS,
  platform-ownership, reason-for-seeking, ideal-salary) — NO letter slot anywhere in the flow
  (letter rides gmaj companion). "Send me similar jobs by creating a job alert" checkbox is
  PRE-CHECKED — marketing consent, uncheck.
- **Step 4 Complete**: final control = `a.form-save` "Finish".

## Mechanics

- `#filter-apply-handler` is the search-filter handler, NOT apply (clicks mount nothing). Real
  apply = `div.btn-apply` (styled DIV).
- **Save & Continue / Finish are `<a class="form-save button default">` ANCHORS — not buttons.**
  Button-only scans miss them (`div.form-buttons` wrapper carries the same text; clicking the
  wrapper does nothing). Click the anchor with the mousedown/mouseup/click dispatch sequence.
- Textarea↔question pairing: ancestor text-walks can FALSE-POSITVE (one box resolved to the
  previous question's text). Pair by GEOMETRY — each question text sits a uniform ~34px above
  its textarea; rect-Y proximity is the authoritative mapping.
- Search-typeahead split: `simple_typeahead_N` (Country) mounts `.simple-typeahead-list` options
  after TRUSTED typing (setter text alone mounts nothing; commit via mousedown/mouseup/click on
  the option). `zipSearchField`/`citySearchField` mounted NO option list under any mechanism
  (trusted click + retype, keyboard nudges, 3.5s waits) — escape-hatch: leave the raw text,
  let Save & Continue validation adjudicate (it passed with raw "<home-zip>"/"<home-city>").
- Re-render wipes: unbound inputs (no id) can lose values across re-renders (Address wiped once
  mid-fill) — final gate readback must re-verify EVERY field immediately before Save & Continue.
- Radio/select commits: native `input.click()` / select prototype-setter + input+change both bind.

## Already-applied state + duplicate-posId adjudication (third encounter this cycle, <tracker-row> — same posId re-dispatch)

- **Check `/profile/my-jobs` FIRST on any CyberCoders dispatch** — "Applied Jobs (N)" + "Applied
  Today" is the authoritative already-applied proof; fills against a transmitted posId are
  duplicates. Row 787 (this morning) and <tracker-row> were the SAME posting: "<employer>" in the
  footer/branding is CyberCoders' PARENT company (NYSE: EFOR), not a client name — client-label
  variants of one posId are one application.
- Already-applied signals on the job page: `div.btn-apply` reads **"Update"** (not "Apply");
  DOM pre-renders `/apply/<applicationId>/personal|work|skills` links (application id ≠ posId);
  no "already applied" body text.
- Application id 954874's enhancement flow (`/apply/<id>/skills`) renders saved content on any
  fresh navigation = server-saved truth; verification = compare answer lengths + rank/year
  values across loads. Years-select VALUES are catalog ids, not option indexes — read the
  rendered label (screenshot), never `option[value]` arithmetic.
- similar-jobs checkbox re-renders CHECKED from server state on every fresh login even after a
  prior session unchecked it (persist only on Finish save) — re-verify per visit.

## Re-login + modal mechanics (session decay, same day)

- Apply-flow URLs bounce to `?session=expired` after ~10–15 min idle (login+Remember-me holds
  longer but decays too); re-login is cheap from the saved profile. Post-login landing is
  `/profile` when no apply intent (with intent it routes to `/apply/<req>/personal`).
- Login modal: header "Sign In" → modal with Email/Password/Remember-me. **The email field
  wipes when the modal's enter-animation re-renders — fill AFTER the modal settles and verify
  the value in-field** (page-wide `input[type=text]` probes read the header search box and
  lie). Password typed via trusted MCP `type` survives; dispatch-submit works, but MCP trusted
  click on the modal's submit is BLOCKED by `div.backdrop` hit-testing even after settle —
  the mousedown/mouseup/click dispatch sequence is the working submit; `backdrop{pointer-
  events:none}` + trusted click is the fallback if dispatch ever fails.
- Profile edits: section edit control = `a.section-edit` "Edit"; save control =
  `span.edit-save-btn.button.default` "Save Changes" (text-scans for ^(save|update)$ miss it —
  scan the class). Contact form binds via prototype-setter + input/change. Profile skills rows
  (parse-seeded junk, e.g. "Amazon Web Services • None") mount their edit controls ASYNC
  (not same-tick) — fix attempts ×2 failed → leave flagged per the searchable-skills escape
  hatch, don't churn.
