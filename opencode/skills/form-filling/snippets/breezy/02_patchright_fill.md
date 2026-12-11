# Breezy HR on the patchright surface — <employer> FDE (<tracker-row>, this cycle, parked at submit)

Surface: patchright MCP (headed real Chrome, persistent profile `~/.config/patchright-fills`).
Form: `<co>.breezy.hr/p/<slug>/apply` — single-page AngularJS, no account, **no server-side
draft** (browser death pre-Submit = full re-fill; see park note at bottom).

## Field-set variance (vs the <employer> entry in SKILL §7)

- NO Desired Salary field on this variant (salary listed on the posting itself).
- Work History / Education are empty "+Add" row sets — skipped, resume PDF carries.
- Note/message essay slot = the **Experience Summary** textarea (`name="cSummary"`);
  Cover Letter textarea = `name="cCoverLetter"`.
- Required: Full Name (`cName`), Email (`cEmail`), resume file, working-rights radio
  (`section_<ts>_question_0`, values Yes/No). Phone (`cPhoneNumber`) not marked required — fill anyway.
- Honeypot: `input[name^="hp_"]` is an **ngModel-bound visible text input**
  (`ng-model="candidate.hp_<rand>"`) — leave EMPTY regardless of visibility.

## Resume upload on patchright

`browser_file_upload({ selector: '#main-attachment', paths: [<pdf>] })` stages `input.files`
byte-exact but Angular does NOT bind from the driver alone — chip never renders.

**This variant's file input reads `ng-pristine ng-valid` even BEFORE upload** (no
`ng-invalid-required` class, unlike <employer>) — class-flip proves NOTHING here.
The filename chip in `document.body.innerText` is the ONLY staging proof.

Fix = breezy/01 main-world injection, proven from patchright's ISOLATED world (inline
`<script>` element still executes main-world). Build the injected script as a FLAT
double-quoted string (see eval gotchas) — no regexes, no `\n` escapes inside:

```js
const expr = `(() => {
  const s = document.createElement('script');
  s.textContent = "(function(){ var el = document.querySelector('#main-attachment'); el.dispatchEvent(new Event('change', {bubbles:true})); el.dispatchEvent(new Event('input', {bubbles:true})); document.body.setAttribute('data-upprobe', String(document.body.innerText.indexOf('<FILE-NAME>') !== -1)); })();";
  document.body.appendChild(s);
  s.remove();
  return document.body.getAttribute('data-upprobe');
})()`;
await tools.patchright.browser_evaluate({ expression: expr }); // 'true' = chip = bound
```

## Verbatim paste gate (cover letter / essay)

Rendered file reads LOSE invisible structure — one transcription drift per letter
("as an engineer" → "as a engineer") was caught this way. BEFORE building the paste string:

```bash
awk '{print NR": "length($0)}' file.txt   # per-line char lengths = the verification contract
cat -A file.txt                            # exposes BOM (M-oM-;M-?), CRLF (^M), trailing spaces
```

- Strip the BOM and `\r` (file artifacts); KEEP trailing spaces (content; Angular may shave
  them — record it, whitespace-insensitive equality still passes).
- Expected textarea per-line length = awk length − 1 per line with `\r` − 1 for the BOM line.
- Build with a lines array + `join(String.fromCharCode(10))`; verify the DOM readback
  per-line against the contract + canary substrings + head/tail.

## patchright browser_evaluate gotchas (cost 3 failed calls this fill)

1. **No nested template literals** in the expression — the expression is serialized; a
   backtick inside a backtick template is a SyntaxError. Build injected page scripts as
   flat double-quoted strings with single quotes inside.
2. **`'\n'` in the expression collapses to a literal newline** during serialization and
   breaks the page-side JS — use `String.fromCharCode(10)`.
3. **Results return as PARSED OBJECTS** (not strings) when the expression returns an
   object — don't `JSON.parse` the result; handle both shapes.
4. `browser_wait_for` states: `attached|detached|visible|hidden` only — no `load`.

## Park doctrine on account-less forms

Submit lives at the bottom of the same page; proof of NOT-submitted = URL still on
`/apply` (`/apply/submitted` is the only true submit state; visible "Application Submitted"
text pre-submit is the hidden `confirmation-container ng-hide` template — proves nothing).
No Review step exists. **Closing the patchright instance destroys the fill** — an
orchestrator "browser_close when done" instruction must not execute here; leave the
instance open, flag the deviation in the report (directive rule in `agent/form-filler.md`).
