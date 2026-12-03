# Breezy HR — hidden AngularJS file input: CDP upload doesn't bind, main-world event dispatch fixes it

Verified 2026-11-30, Cyber Advisors fill (agent-browser MCP on fills-Helium, `mcp-fills.zsh` wrapper).
Surface: `<co>.breezy.hr/p/<slug>` apply modal. The resume `input[type=file]` is a HIDDEN
AngularJS widget: `ng-model="candidate.resume"`, `ng-file-select="onFileSelect($files)"`,
`style="display:none"`, classes `attachment ng-pristine ng-invalid ng-invalid-required`.

## The trap

`agent_browser_upload({ selector: 'input[name="cResume"]', files: [<pdf>] })` stages the file
correctly — `input.files[0].name` reads back the staged PDF — but Angular NEVER binds:

- classes stay `ng-pristine ng-invalid` (no change event reached the app)
- no filename chip renders
- Submit → "A resume is required"

**`input.files` readback LIES as staging proof on this ATS.** Real evidence = chip + `ng-valid`.

## Diagnosis probe (agent_browser_eval)

```js
(() => {
  const inputs = [...document.querySelectorAll('input[type=file]')].map((el, i) => ({
    i, name: el.name, id: el.id,
    visible: !!el.offsetParent,
    files: el.files ? [...el.files].map(f => f.name) : null,
    ng: ['ng-pristine','ng-dirty','ng-invalid','ng-valid'].filter(c => el.classList.contains(c)),
    parent: el.parentElement ? el.parentElement.outerHTML.slice(0, 300) : null
  }));
  const t = document.body.innerText;
  return JSON.stringify({
    inputs,
    chip: t.includes('<staged-filename>'),
    validation: (t.match(/[^\n]*required[^\n]*/gi) || []).slice(0, 4)
  });
})()
```

Expect: `ng` contains ng-pristine+ng-invalid, chip=false, "A resume is required" present.

## FAILED — do not retry: eval-world event dispatch

Dispatching `change`/`input` Events via `agent_browser_eval` is a SILENT NO-OP (classes stay
pristine/invalid). The eval runtime runs in an ISOLATED world — `window.angular` is undefined
there too (`err:angular is not defined`), and dispatched events don't reach the app's listeners.

## WORKING — main-world inline `<script>` injection

Inject a script element; its text executes in the page's own JS world where the app's
listeners live. Runs the dispatch there and reports back via a DOM attribute:

```js
(() => {
  const s = document.createElement('script');
  s.textContent = `(function(){
    var out = {};
    try {
      var el = document.querySelector('#main-attachment');   // Breezy resume input id
      if (!el) { out.error = 'no input'; }
      else {
        el.dispatchEvent(new Event('change', {bubbles:true}));
        el.dispatchEvent(new Event('input',  {bubbles:true}));
        out.afterDispatch = el.className;
        out.chipVisible   = document.body.innerText.indexOf('<staged-filename>') !== -1;
        out.stillRequired = document.body.innerText.indexOf('A resume is required') !== -1;
      }
    } catch (e) { out.fatal = String(e).slice(0, 200); }
    document.body.setAttribute('data-upprobe', JSON.stringify(out));
  })();`;
  document.body.appendChild(s);
  s.remove();
  return document.body.getAttribute('data-upprobe') || 'probe-did-not-run';
})()
```

Proven result (input dispatched from main world): classes flip
`ng-pristine ng-invalid` → **`ng-pristine ng-valid ng-valid-required`**, chip renders,
"A resume is required" gone. (Same run: `window.angular` was FALSE even in the main world —
Breezy bundles AngularJS without exposing the global — so the scope-poke path
(`angular.element(el).scope().onFileSelect(...)`) is unavailable; plain main-world dispatch is the recipe.)

## Submission proof

Post-submit URL: `<apply-url>/submitted` (tab navigates away from `/apply`). The
"Application Submitted / submitted successfully" text visible BEFORE submit is the hidden
confirmation template (`confirmation-container ng-hide`, display:none, 0×0 rect) — text
presence proves nothing; check computed display + rect, or the URL.

## Other fields (all bind via the plain fill tool)

- Required: Full Name, Email, Phone, Desired Salary (plain number; currency select defaults
  USD, period defaults Yearly).
- Honeypot `input[name^="hp_"]` — leave EMPTY.
- Optional: SMS-consent checkbox (informational texts — user's call), Address, Experience
  Summary, Work History, Education, Cover Letter textareas.
- Cover letter verify: head + tail + canary substrings; Angular whitespace normalization can
  shave chars (2189 → 2184 observed, whitespace-insensitive diff equal, zero content diffs).
