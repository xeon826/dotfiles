# tabgroup-ext — OpenCode tab anchor

Unpacked Chromium extension loaded in Josh's **Helium** (works on any Chromium
≥89). Keeps all agent-browser fill tabs visually contained:

- Any tab whose URL commits with the **`#opencode`** fragment is relocated into
  a dedicated agent window and a cyan tab group titled **"OpenCode"**.
- The fill recipe (form-filling SKILL.md §1) appends `#opencode` to every
  agent-opened URL — that is the entire integration contract.
- Only **ungrouped** marker tabs are touched; user-grouped tabs are never
  re-homed. The fragment is never sent to servers and changes no site
  behavior (pure local marker; commit URLs carry it so `tabs.onUpdated` sees it).
- The agent window/group ids live in `chrome.storage.session` — cleared on
  browser restart, so the first marker tab of each browser session creates a
  fresh window. If Josh closes the agent window mid-day, the next marker tab
  recreates it (not focused, so his current window keeps focus).

## Load (once, after every Helium profile reset)

1. Open `chrome://extensions` in Helium (Helium uses the Chrome Web Store UI).
2. Enable **Developer mode** (top-right toggle).
3. **Load unpacked** → select this directory
   (`~/.config/opencode/skills/form-filling/tabgroup-ext/`).
4. After editing `background.js`: click the extension card's **Reload** ↻ —
   service workers only pick up code changes on reload.

## Verify

From a shell with the CDP attach env set (SKILL.md §1):
`agent-browser --session <name> tab new "https://example.com/#opencode"` —
the tab should jump into a new window as a cyan "OpenCode" group within a
second of page commit. Visual check: it's on Josh's screen, not CDP-visible.
