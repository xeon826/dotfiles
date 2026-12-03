# Greenhouse job-board form — one-step commit on the agent-browser MCP surface.

Proven this cycle Honeycomb re-stage (job-boards.greenhouse.io, remix-css react-select
UI) on workspace agent-browser MCP tools (fills Helium, headed). Supersedes the 18+20
two-step dance for MCP-surface fills: committing the OPTION element's own
`__reactProps$.onClick()` runs react-select internals (`i.selectOption(z)`) →
form-level onChange → answers store, ALL IN ONE STEP. Store verified holding every
value (race, veteran_status, question_*, pronouns array, location geocode) with NO
separate store dispatch — unlike snippet 18's select-level `props.onChange`, which
only updates display state and needs snippet 20's dispatch fix.

## What does NOT commit (re-proven this fill — don't retry)

- `agent_browser_select` by a11y ref: reports `selected:[...]`, store stays empty.
- JS `el.click()` on the option: react-select options handle mousedown, not click.
- Full synthetic sequence (pointerdown→mousedown→pointerup→mouseup→click) with
  coordinates: display unchanged, menu closes.
- a11y-ref CDP click on the option: lands stale/outside → closes menu, no commit.

## 1. Binding preamble — EVERY execute block (t2-fallback incident this cycle)

Opening a URL with `#opencode` triggers tabgroup-ext relocation which silently
breaks the session binding → calls fall back to an arbitrary active tab (a staged
n8n form took a near-miss). After ANY first tab-opening call, re-bind and verify:

```js
await tools["agent-browser"].agent_browser_tab_switch({ tab: "t5" });
const url = await tools["agent-browser"].agent_browser_get_url({});
if (!String(url?.response?.data?.url).includes("greenhouse")) throw new Error("BIND FAILED");
```

## 2. Commit driver (per widget): open menu → scoped option pick → onClick()

```js
// open: fake mousedown on the CONTROL div (input ancestor walk can hit the wrong
// handler — gender needed the control); fallback real CDP click on #id
const open = await tools["agent-browser"].agent_browser_eval({ script: `
  (() => {
    const inp = document.querySelector('#${id}');
    if (!inp) return 'NOINPUT';
    if (inp.getAttribute('aria-expanded') === 'true') return 'ALREADY';
    const ctrl = inp.closest('.select__control') || inp;
    const pk = Object.keys(ctrl).find(k => k.startsWith('__reactProps$'));
    if (pk && ctrl[pk] && ctrl[pk].onMouseDown) {
      try { ctrl[pk].onMouseDown({ preventDefault(){}, stopPropagation(){}, persist(){}, currentTarget: ctrl, target: ctrl, button: 0, nativeEvent: {} }); return 'FAKE'; } catch (e) { return 'FAKEERR'; }
    }
    return 'NOPROPS';
  })()` });
await tools["agent-browser"].agent_browser_wait_ms({ ms: 400 });
// FLYOUT TOGGLE RACE: clicking #id when the menu is already open CLOSES it.
// Always re-read aria-expanded; only CDP-click when not 'true'.
// commit: scope the listbox to THIS widget (ancestor walk) — race/hispanic share
// option text ("Decline To Self Identify"); global option search = clobber risk
const commit = await tools["agent-browser"].agent_browser_eval({ script: `
  (() => {
    const inp = document.querySelector('#${id}');
    const lbs = [...document.querySelectorAll('[role=listbox]')].filter(l => !l.hidden && l.getClientRects().length);
    const mine = lbs.find(lb => { let p = lb; for (let i = 0; i < 8 && p; i++) { p = p.parentElement; if (p && p.contains(inp)) return true; } return false; })
      || (lbs.length === 1 ? lbs[0] : null);
    if (!mine) return JSON.stringify({ err: 'no listbox', n: lbs.length });
    const opt = [...mine.querySelectorAll('[role=option]')].find(o => o.textContent.trim() === '${optText}');
    if (!opt) return JSON.stringify({ err: 'no opt' });
    const pk = Object.keys(opt).find(k => k.startsWith('__reactProps$'));
    if (!pk || !opt[pk].onClick) return JSON.stringify({ err: 'no onClick prop' });
    try { opt[pk].onClick(); return JSON.stringify({ committed: true }); }  // zero-arg closure; event ignored
    catch (e) { return JSON.stringify({ committed: false, e: String(e).slice(0, 80) }); }
  })()` });
// verify display: walk up from input to first .select__single-value
```

## 3. Answers-store verification — scan queue.lastRenderedState TOO

Store hook signature: object with `first_name` + `race` + `question_*` keys (19
keys pre-upload, 23 after file answers land; NO hispanic key by design — Hispanic
selection doesn't store; race=Decline unmounts the race input and the hispanic
control displays "Decline To Self Identify" as the designed echo; location may
re-render an empty visible input while the store holds location/lat/lng/country).

```js
// fiber DFS from any input's apex; scan ALL of: h.memoizedState,
// h.queue.lastRenderedState (the store can live here ONLY — memoizedState-only
// scans report "store not found"), refs' .current, and props.answers.
```

## 3b. Answers-store values are option VALUES, not render indexes (re-stage 3, this cycle)

Committing `[role=option]` index N does NOT reproduce store value N: gender index 1
committed "Female" whose store value was "2" (target was gender=1 = "Male"). Read the
value→label map from the consumer fiber (walk `return` for memoizedProps.options:
`{v:"1",l:"Male"}...`), then commit BY LABEL. Veteran_status needed a retry commit after
a display/store desync (display right, store stale "2") — plain re-open+re-commit landed
store "1"; snippet-20 dispatch was armed but not needed. Fake-mousedown menu-open failed
silently this pass (0 listboxes) — trusted MCP click on `#id` is the reliable open
(skipping when aria-expanded=true; flyout trap unchanged). Location: store lives in
`queue.lastRenderedState` (memoizedState scan shows stale 13-key copy); live store hit
17 keys after location commit, 21 after uploads (adds resume/resume_text/
cover_letter/cover_letter_text). Submit click does not advance silently: GH fires an
EMAIL VERIFICATION GATE — "A verification code was sent to <email>; enter the
8-character code" + 8 boxes = the park state (code lands in the applicant inbox, expiry
unknown). Honeycomb form has NO source question — <employer> "source" is not fillable on
this board; bare-URL reopen drops any gh_src param from the original link.

## 4. Upload staging — tool success ≠ staged (Josh eyeball incident this cycle)

`agent_browser_upload({ files: [...], selector: "#resume" })` returns `uploaded:1`
instantly; S3 POST runs async for ~60-90s. Mid-flight the file input DETACHES from
the DOM (verification evals then return NOINPUT). Verify staging by:
- network: 2x `POST grnhse-prod-jben-us-east-1.s3.amazonaws.com -> 201`
- DOM: filename chips `Honeycomb-<applicant-surname>-Resume.pdf` / `...-Cover-Letter.pdf`
  rendered in the Resume/CV + Cover Letter slots with Remove/× controls
- store gains file-answer keys (19 → 23 keys)
Screenshot-verify the chips before parking at Review.
