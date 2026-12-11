# greenhouse/26 — <employer> Orchestration (<tracker-row>, parked at review)

this cycle, agent-browser fills-Helium, `job-boards.greenhouse.io/<employer>/jobs/<posting-id>`
(via Indeed link-out `viewjob?jk=8000504a6d53535e` → onboarding → thirdpartysignin → GH).
Full form fill, parked at Submit; Josh owns the click (<employer> GH email-code gate expected — 8-char
code mailed at submit, this cycle precedent).

## What's new on this board

- **EEO race select mounts DYNAMICALLY and COUPLES with Hispanic (<employer> loop, nastier variant):**
  committing race="Decline To Self Identify" flipped the Hispanic display to "Decline" AND then
  UNMOUNTED the race select entirely (raceBefore re-locate read `raceId:null`). Restoring
  Hispanic="No" cleared the race store + remounted it at "Select...". Banked combo impossible —
  same verdict as greenhouse/22 + <employer>/25. **Stable end-state: Hispanic=No + EEO race unanswered
  (field confirmed optional: aria-required=false)** + flag at handoff. Demographic race (below)
  still carries the decline chip.
- **THREE race questions total**: (1) Demographic Survey "How do you identify? (race/ethnicity)"
  = MULTI-select with hideSelectedOptions — committed value renders as `[class*="multiValue"]`
  CHIP and VANISHES from the menu on reopen; singleValue scans MISS it (chip = proof).
  "I prefer not to say" = decline equivalent (no Decline option on this one). (2) EEO
  "Are you Hispanic/Latino?" Yes/No/"Decline To Self Identify". (3) EEO "Please identify your
  race" (id `race`, optional) — mounts late; **scan for late-mounting placeholders
  (`[class*="placeholder"]` visible + /select/i) + a final SCREENSHOT before declaring done —
  the screenshot caught it after DOM scans passed.**
- **previously-employed is NOT Yes/No**: five options ("I have not previously been employed at
  <employer>" / full-time / part-time / intern / contractor). Exact-"No" matcher finds nothing.
- **How-heard = 15-option list** ("Indeed" at option-11): menu bottom sits UNDER
  `#demographic-section`'s `div.body` → trusted option-click errors "covered by div.body".
  Fix = type-to-filter collapse + **Enter** (keyboard commit bypasses the covering element;
  `agent_browser_press({key:"Enter"})` works — success flag may be undefined but commit verifies).
- **Digit-leading react-select field ids** (Demographic questions `<posting-id>`/`<posting-id>`):
  `#<posting-id>` is invalid CSS — use `[id="<posting-id>"]` (re-proven).
- Pronouns option text is "He/him/his" — enumerate-first; exact-match assumptions cost a menu
  left open (which then covers the NEXT field — the leftover-dropdown trap, self-inflicted).
- Veteran option set: "I am not a protected veteran" / "I identify as one or more of the
  classifications of a protected veteran" / "I don't wish to answer" (<employer> 1/2/3 map).
- **No cover-letter slot, no comp/years/degree/start/relocate fields.** Locked answers that
  applied: sponsorship No ×2, previously-employed not-employed, state Florida, how-heard Indeed.
- TWO gender questions (Demographic identity + EEO Gender) — answered both Male, consistent.

## Mechanics that held (re-proven)

- <employer>/25 recipe end-to-end: click-open → enumerate `[id*="option"]` offsetParent-filtered →
  exact-click → verify via singleValues array; type-collapse + Enter recovery for covered options.
- Menu-dismiss between fields: blur the `[class*="menu-is-open"] input` (Escape fails).
- Upload: `agent_browser_upload({selector:"input#resume", files:[abs-path]})` — input MORPHS AWAY
  post-upload + filename text renders = staging proof (no `_initialData` on GH; chip/filename).

## Session-level facts

- **GH form state survives an opencode SERVER RESTART client-side** — browser untouched, tab
  binding + all committed fills intact; fresh MCP spawn re-attaches to the same fills instance.
  Resume mid-lane on catalog restore; only the interrupted call (upload) needed redoing.
- Typed-MCP wrapper: extracting a bare function ref (`const E = tools[...].eval`) explodes args
  character-by-character — always call through an arrow wrapper on the namespace object.
- `setTimeout` still absent in Code Mode — `agent_browser_wait_ms` only.

## gmaj pipeline note (for the playbook owner)

`set_resume` typed schema REQUIRES `resume_id` + `section_slugs` explicitly (omitting both
fails arg validation with "Missing key"). Safe full-document pattern: `section_slugs` listing
ALL six slugs + complete content object (equivalent to full replacement, no wipe risk).
Clone id this run: **160** ("<employer> — software engineer ii fullstack capital orchestration").
