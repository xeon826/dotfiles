# Greenhouse remix-css long form — dispatch-sequence select fills, guarded fills, park (<employer> this cycle, <tracker-row>, parked at review)

Surface: agent-browser MCP on fills-Helium (9223), headless-safe. Proven end-to-end on
job-boards.greenhouse.io/<employer-board-slug> (job <posting-id>): 14 select fields,
location typeahead, cover-letter paste, resume upload — all committed with chip proof.

## 1. Open + pick a remix-css react-select menu (atomic async eval)

Bare `el.click()` is a NO-OP on these menus (open-then-close; `aria-expanded` stays
false) — react-select listens for **mousedown**. Fire the full mouse sequence, wait
in-page, scan options SCOPED to the input id, pick, verify chip — all in ONE eval
(menus auto-close between eval roundtrips ~10-20s; split-pass open/pick fails):

```js
// want must match the option text EXACTLY (watch apostrophes: "I don't wish to
// answer" uses a straight quote — a curly escape aborts the pick)
const script = `(async () => {
  if (!location.href.includes('<ats-host>')) return JSON.stringify({ ABORT: true }); // tab-war guard
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const fire = el => { const r = el.getBoundingClientRect(); const x = r.x + r.width/2, y = r.y + r.height/2;
    for (const type of ['mousedown','mouseup','click']) el.dispatchEvent(new MouseEvent(type, { bubbles: true, cancelable: true, clientX: x, clientY: y, button: 0 })); };
  const sel = document.getElementById('<inputId>');           // e.g. country, question_19447...
  const inputId = sel.id.replace(/\\[\\]$/, '');               // multi-selects carry []
  sel.scrollIntoView({ block: 'center' });
  fire(sel);
  await sleep(450);                                            // menu mounts on next tick
  let opt = Array.from(document.querySelectorAll('[id^="react-select-' + inputId + '-option"]'))
    .find(e => e.getBoundingClientRect().height && (e.textContent||'').trim() === '<Want>');
  if (!opt) { fire(sel); await sleep(550); opt = /* re-scan */; }
  if (!opt) return JSON.stringify({ ABORT: 'option missing' });
  fire(opt);
  await sleep(400);
  return JSON.stringify({ picked: '<Want>' });
})()`;
```

Option ids embed the input id: `react-select-<inputId>-option-N` (multi-selects drop
the `[]`). ALWAYS scan scoped — document-wide option scans CROSS-CONTAMINATE once two
menus are open at once (remix-css lets menus accumulate; a dump pass left 5 open).
Question selects can also be resolved by label walk (label → climb to nearest
`input[class*="select__input"]`) when ids churn between renders.

## 2. Verification: multiValue-style chips for ALL selects

On remix-css long forms EVERY select renders its committed value as a
**multiValue chip** (single-selects too). `[class*="singleValue"]` sweeps MISS them —
verify per field via control text or:

```js
Array.from(ctrl.querySelectorAll('[class*="multiValue"]')).map(e => e.textContent.trim())
```

Field-attributed chip map (chip → climb to owning input id) is the fast full-form
sweep; a chip sitting in a shared ancestor can LEAK a sibling field's value — always
attribute, never read "the nearest chip".

## 3. Location typeahead

Open with the dispatch sequence, prototype-setter type the city (fires the filter),
poll scoped options, exact-match "City, State, United States" (decoy pair FL/PA
observed), dispatch-click the option. Chip = registration proof.

## 4. Cover letter paste slot (Enter manually)

Click "Enter manually" in the cover-letter group (walk up from `#cover_letter` input,
find the button, plain el.click() works) → `#cover_letter_text` mounts → base64 route:
shell `base64 -w0 letter.txt` → in-eval `atob()` → textarea prototype setter + input +
change events → verify `len === expected` + anchors. Byte-exact incl. terminal newline
(1572/1572 here; re-proven 3rd time).

## 5. Phantom SSR questions

Pre-hydration DOM can carry questions the hydrated app DROPS (observed: how-heard*,
agent/automation essay*, compensation acknowledgment, feedback preference, employment
dates, discipline). Dump BEFORE reload catches them; after any reload re-inventory —
fill only the hydrated form's fields, flag the vanished ones at review.

## 6. Park hygiene

Close every lingering menu before parking: loop all select ids, count SCOPED visible
options, fire once if open, verify closed; global `[id^="react-select"][id*="option"]`
visible count must be 0. Synthetic outside-click does NOT close these menus; the
toggle does. Submit button stays untouched (autosubmit gate).

## 7. Tab-war fills (contested browser)

Sibling lanes close tabs — 3 fill-tab generations + 2 parked tabs died this session.
Every eval starts with a `location.href` guard (ABORT on mismatch = zero wrong-tab
writes across the whole session); refills after tab death are full (Greenhouse has no
draft and localStorage does not restore). One mega-block (upload → contact → letter →
widgets) fits inside a ~40-60s kill window.
