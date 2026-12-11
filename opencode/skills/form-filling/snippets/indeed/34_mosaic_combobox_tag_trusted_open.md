# Indeed Mosaic combobox open+commit — tag + trusted-click ladder (this cycle, <employer> <tracker-row>)

Context: how-heard "How did you hear about this opportunity?" DIV combobox on
applybyapplyablejobid questions page. The <employer> dispatch-sequence
(mousedown→mouseup→click on the combobox div) and the <employer> fiber-onMouseUp
opener BOTH failed (aria-expanded stayed false).

Working ladder (agent-browser MCP on fills-Helium):

1. Tag the combobox (2nd `[role=combobox]` on this page — country is 1st; its
   252-option listbox pollutes document-wide `[role=option]` scans, so always
   scope to the tagged element's own listbox):

```js
const how = [...document.querySelectorAll('[role=combobox]')][1];
how.setAttribute('data-ab-tag', 'howheard');
```

2. Trusted MCP click OPENS it (dispatch + fiber do not):

```
agent_browser_click({ selector: '[data-ab-tag="howheard"]' })
```

   Verify: `aria-expanded:"true"` + the field-scoped listbox
   (`document.querySelectorAll('[role=listbox]')[1]`) has visible options.

3. Tag the exact-text option; a trusted click on it FAILS with
   `covered by <div#Popup-…>` (the popup wrapper sits on top) — commit via the
   dispatch sequence ON THE TAGGED OPTION instead:

```js
const lb = document.querySelectorAll('[role=listbox]')[1];
const opt = [...lb.querySelectorAll('[role=option], li')]
  .find(o => (o.innerText || '').trim() === 'Job Board (Indeed, Glassdoor, etc.)');
opt.setAttribute('data-ab-tag', 'howopt');
for (const t of ['mousedown', 'mouseup', 'click'])
  opt.dispatchEvent(new MouseEvent(t, { bubbles: true, cancelable: true }));
```

4. Verify committed: combobox innerText === option text AND aria-expanded false
   (menu closed). Text-fill ladder for the same page's inputs: prototype setter
   + input + change events on the stable `q_<hash>` name attributes binds fine
   (email/start-date/salary overwrite verified, zero errors on Continue).
