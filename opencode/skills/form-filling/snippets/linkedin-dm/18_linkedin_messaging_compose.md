# LinkedIn messaging overlay — compose + send InMail/message (browsermcp or browser-harness js())

PROVEN this cycle (<employer> #<tracker-row> CTO InMail, sent 02:26 ET, verified in-thread).
Surface: linkedin.com/messaging/compose overlay opened from a profile "Message"
link. The whole messaging UI lives inside an IFRAME — element refs from the
agent tool resolve cross-frame, but raw `document.querySelector` does NOT.

## Recipes

1. **Composer is iframe-scoped.** For script access, traverse iframes:
   `for (const f of document.querySelectorAll('iframe')) { try { const doc = f.contentDocument; ... } catch(e){} }`
   (same-origin, contentDocument always reachable; bail per-frame on errors).

2. **Body = contenteditable**, `[aria-label*="Write a message"]` inside the
   iframe. Fill via `el.focus(); doc.execCommand('insertText', false, body)` —
   goes through the editor's input path (React state updates, Send enables),
   no synthetic key events (Enter would risk premature send).

3. **`insertText` EXPANDS newlines (~2.5x):** inserting `"a\n\nb"` renders
   `a\n\n\n\n\nb`. Fix: insert blocks separated by SINGLE `\n` — renders as
   clean `\n\n` (one blank line per paragraph).

4. **Subject:** plain textbox `[aria-label*="Subject"]` (value `(optional)`),
   normal fill works — but browsermcp `fill` on the element REF is more
   reliable than iframe-scoped selectors for this one.

5. **Send button** (`button`, label "Send") is `disabled` until body non-empty.
   Click by tool ref (cross-frame resolved). Post-send the whole overlay
   UNMOUNTS — composer selector disappearing = sent.

## Verify-before-send (irreversible action)

Read back in one iframe pass: subject value, body `innerText` (start/end/
length/target phrases like the superscript `AI²`), `sendBtn.disabled === false`.
After clicking Send, confirm: thread `innerText` contains a body-unique
sentence AND composer is gone. If a batched command batch fails to parse
(e.g. unbalanced quote in a `find` arg), assume NOTHING ran — re-check state
before re-clicking Send (double-send check: thread sentence + composerLen==0).

## Pre-filled context discovered (use for follow-ups)

- Dalke thread pre-existed (prior conversation) — messaging lands as normal
  message, not InMail-credit spend, when a thread/connection exists.

## Connection invitation flow (profile page, this cycle Kayleigh Crow — proven)

- Profile "Connect" often hides under **"View more options"** (top card, `button[aria-label="View more options"]` ×3 — take the FIRST). Coordinate `click_at_xy` FAILED to open it; **JS `el.click()`** toggled `aria-expanded` → dropdown renders as plain `<a>` items ("Connect", "Block", "Copy link") with NO `role="menu"` — scan `a` elements by exact text, not menu roles.
- Menu "Connect" `<a>.click()` opens the invite modal. The modal does NOT use `role="dialog"` — locate by text probes ("Add a note to your invitation", "0/300" counter).
- "Add a note" is a **SPAN inside the modal, not a button** (`closest('button')` fails) — click the span directly, or it may already be expanded.
- Note editor = **tiptap ProseMirror `[contenteditable="true"]`** (class contains ProseMirror), NOT a textarea. Fill: `el.focus()` + `document.execCommand('insertText', false, NOTE)` — React state binds, counter updates (235/300 verified). Verify `el.textContent === NOTE` exactly before Send.
- Send = visible `button` with exact text "Send". Post-send: modal gone + profile button reads **"Pending"** = invitation sent.
- Gotchas: harness `switch_tab` may not move the horse marker — prefer `new_tab(url)` for the target page; stale coordinate "More" clicks leave `aria-expanded` false — re-check state instead of blind re-clicks (a "Send" button without a filled note field = bare invitation about to go out).
- Same-day harness lesson: `cdp('Target.closeTarget', ...)` FAILS with dict params ("Failed to deserialize params.targetId") — pass a JSON string: `json.dumps({'targetId': tid})`.
