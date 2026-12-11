# LinkedIn New-message popup — compose + fill (agent-browser MCP era)

Surface: profile "Message" link → "New message" popup overlay. Composer contenteditable
lives inside a FULL-VIEWPORT iframe (messaging Ember mini-app; body classes
`render-mode-VANILLA nav-v2 ember-application`). Frame indexes CHURN as extra iframes
mount/disappear — re-scan every call, never cache a frame index. Proven this cycle
(<employer> first-contact DM lane; re-proven ×2 after a server restart killed the bound
tab mid-compose).

## JS input is DEAD on this popup — do not retry the ladder

- `el.focus()` / `contentWindow.focus()` + `el.focus()` / synthetic FocusEvent: all leave
  `doc.activeElement !== editor`.
- Range + selection anchoring inside the editor: rejected (`rangeCount` 0 / `anchorNode`
  null after addRange).
- `doc.execCommand('insertText', …)`: returns false (editing host lacks browsing-context
  focus — this lane's window is seat-unfocused by containment).
- Synthetic `beforeinput` (`insertText` / `insertParagraph`): dispatched non-defaulted but
  NOTHING landed (editor ignores untrusted input events).

## Working text recipe (driver input path)

1. Snapshot → find `[textbox] "Write a message…"` ref (composer editor). Refs resolve
   cross-frame.
2. `type {selector:"@eN", text: PART1, clear:true}` — lands exactly (verified len 8 for
   the greeting). No newline in this stage.
3. Newline mechanics — `press {key:"Shift+Enter"}` fires a REAL trusted Enter+shift
   keydown. Composer stays mounted (LinkedIn sends on bare Enter only — Shift+Enter is the
   designed line-break chord). While the trailing block is empty, one Shift+Enter renders
   innerText +3 newlines; `press {key:"Backspace"}` collapses to the clean prefix.
4. `type {selector:"@eN", text: REST, clear:false}` — appends at the caret.
5. VERIFY GATE: `ed.innerText === canonical` (embed canonical as base64, `atob` in-page;
   compare len + head + tail + firstDiff). Measure canonical length from STAGED BYTES in
   the shell — never trust the brief's stated char count (a brief said 288, the real text
   was 290).

## Keydown-recorder instrumentation (before ANY press)

```js
doc.addEventListener('keydown', e => (doc.__kdLog = doc.__kdLog || [])
  .push(e.key + (e.shiftKey ? '+shift' : '')), true);
```
Install in top doc + every frame, press, then read the log: proves the driver emits
trusted key events AND that the chord parsed as `Enter+shift` (not a bare Enter). This is
the deterministic branch point — do not press send-adjacent chords blind.

## Action row — snapshot tail is the only reliable map

DOM scans by class/text MISS the footer controls (icons are not `<button>`-tagged, the
paperclip has no aria-label, the 10 `aria-label="Send"` anchors in the top doc are hidden
template copies `vis=false` at y≈1509). The a11y SNAPSHOT TAIL (refs just past the
composer textbox) exposes the real named controls:
`[button] Send` / `Draft a message` / `Attach an image` / `Attach a file` /
`Open Emoji Keyboard` / `[heading] New message` / `Close your draft conversation`.

## Attachment — RAIL-DEAD on the popup (park at pre-send)

- NO `input[type=file]` exists in ANY frame while the popup is open; the paperclip
  ("Attach a file") creates its input lazily AT CLICK TIME and immediately `.click()`s it
  → NATIVE OS chooser (leaked-dialog rail; this stack leaks choosers proven ×2 this
  cycle on styled upload buttons).
- Safe probe that proves deadness without risk: `agent_browser_upload` aimed at the
  button ref errors `CDP error (DOM.setFileInputFiles): Node is not a file input element`
  BEFORE any click — no chooser, no side effect.
- Standalone pivot `/messaging/thread/new/`: DOES mount persistent inputs in the top doc
  (`attachment-input-ember*`, accept list includes .pdf, class
  `msg-form__attachment-upload`) — BUT the mounted form is the THREAD-FOOTER variant
  (`msg-form--thread-footer`: no To field, no subject, hidden thread-bound inputs) →
  WRONG-RECIPIENT HAZARD on first-contact DMs. Hard stop unless the recipient binding is
  provable in-DOM. (Also: its composer inputs scan as plain top-doc elements — no iframe
  barrier — so if a true compose card ever mounts there, the whole flow is simpler.)

## Park doctrine for this surface

Composer state is CLIENT-ONLY — no server draft. Closing the browser/tab kills the fill.
At pre-send park: liveness re-check (innerText === canonical) AT HANDOFF TIME (not just
at park time), screenshot the composer, keep the tab alive, hand the human the exact
remaining step (paperclip → pick staged file → verify chip → Send, or attach + hand back
for verify+send). Post-send: the overlay UNMOUNTS = sent; verify the thread shows a
body-unique sentence + attachment chip, screenshot.
