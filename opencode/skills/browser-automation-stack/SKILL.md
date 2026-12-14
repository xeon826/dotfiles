---
name: browser-automation-stack
description: >
  Routing and wiring for the three browser automation surfaces: agent-browser
  (job application fills, headed + headless/public work), BrowserOS neo
  (dedicated agent browser for logged-in non-fill work like gmail/gmaj-prod),
  and browser-harness / browser-use CLI (real-Chrome attach fallback for
  fingerprint walls and SSO-gated fills). Use when choosing a browser surface,
  wiring agent-browser to Helium/Chrome over CDP, running job fills, or
  debugging MCP browser session failures.
---

# Browser automation stack

## Surface routing

- **agent-browser, headed** = the job-application fill surface; the fills profile carries per-site login state (one-time login ceremony per site, creds via Bitwarden MCP; cookies persist there).
- **agent-browser, headless** = public-site / non-login work (global plain entry).
- **BrowserOS neo** = logged-in interactive non-fill work (gmail, gmaj-prod): prefer neo over agent-browser/browsermcp. If neo tools report "browser session not connected", the app isn't running — tell Josh; never silently fall back.
- **browser-harness** = fallback for fills that fingerprint headless/XWayland or gate on real-Chrome SSO; also real-Chrome logged-in + Python-cell composition.
- neo usage doctrine lives in the app-managed `skills/browseros-neo/` skill (overwritten by app updates — do not edit it); this file is machine facts only.

## agent-browser

Config `~/.agent-browser/config.json` (symlink to `~/dotfiles/agent-browser/config.json`): launch args `--use-angle=gl,--ozone-platform=x11` — ANGLE-GL keeps WebGL hardware-accelerated in headless; x11 pins XWayland (the old vulkan pair made headed windows map without presenting frames — "transparent window", `hyprctl clients` reports `workspace: null` while it renders fine; not a breakage signal). 15-minute idle timeout auto-closes headless. Also an opencode MCP server (`core,network` profiles) — prefer typed tools; the CLI works for everything. No config viewport key: `agent-browser set viewport 1440 900` per session. Run `agent-browser close --all` when done. A CPU-spinning `chrome --type=gpu-process` under `~/.agent-browser/browsers/` means the config was bypassed — check the config first. Kill scoped with `pkill -f '.agent-browser/browsers/chrome'`; never blanket `pkill chrome`.

### Real-browser attach

Default for login-gated/fingerprint-sensitive work. Attach to the REAL browser, never bundled CFT (real profile = live sessions + real fingerprint).

- **Primary: Helium** via `~/.local/bin/helium` → `~/dotfiles/helium-wrapper.sh`, pinning `--remote-debugging-port=9222` (CLI switch needs no approval dialog; Chromium branding allows it on Chrome 136+). Attach via `AGENT_BROWSER_CDP` = the `webSocketDebuggerUrl` from `curl http://127.0.0.1:9222/json/version` — the ws GUID rotates every run, read fresh each session; `mcp-helium.zsh` automates this. `/json/version` answering proves flag mode (approval mode 404s by design).
- **Fallback: toggle mode** (Helium started without the wrapper, or Google Chrome 157 Default profile): `agent-browser --auto-connect --pin-tab …`, discovery via `~/.config/google-chrome/DevToolsActivePort` (line 1 = port, line 2 = ws path; dynamic port, re-read every session). The file can be STALE while flag mode is active — `mcp-helium.zsh` liveness-checks both paths.
- **Trap**: `connect <port|ws>` silently falls back to bundled CFT on toggle-mode endpoints — `[agent-browser] launched browser` in output means attach FAILED; use the `AGENT_BROWSER_CDP` env route.

### Autonomy + containment

- `--pin-tab` binds the session to its own new background tab instead of his active one; background tabs get throttled → `agent-browser tab keep live`.
- Marker contract: agent-opened tab URLs carry a `#opencode` fragment; the companion extension (`~/.config/opencode/skills/form-filling/tabgroup-ext/`) relocates + groups them into a dedicated OpenCode window.
- CDP MOUSE input lands on unfocused/hidden windows without moving his cursor; trusted KEY events drop without real seat focus (`document.hasFocus()` can lie true on Wayland; `visibilityState` stays `visible`). Type via `keyboard inserttext` / `Input.insertText` after JS `el.focus()`; real key events (Enter commits) are the only legitimate focus-borrow.
- Hyprland scoping in `hypr-custom/rules.lua`: `class = "^(agent-browser|form-fill-helium)$"` → `special:form-fill silent` + `no_initial_focus` + `suppress_event activate`. Scratchpad toggle SUPER+C; send a focused window there with SUPER+SHIFT+U.
- **SAFETY**: run every CLI call with `AGENT_BROWSER_PIN_TAB=1` — unpinned, a binding broken by relocation SILENTLY falls back to an arbitrary daemon tab; pinned, it fails loud (`tab_gone`). A dead binding stays dead for the session — re-bind with `tab new <url>`. After relocation re-bind explicitly (`tab tN`) and verify `get url` before selector-less eval/type/click.

### Job fills workflow

Filled via `~/Documents/job-search/.opencode/opencode.jsonc`, whose MCP command is the `mcp-fills.zsh` wrapper (dotfiles/agent-browser; `mcp-helium.zsh` = manual fallback): manages a dedicated Helium instance for fills — `--class=form-fill-helium --remote-debugging-port=9223 --ozone-platform=x11` (launch-if-not-live, attach-if-live; log `~/.local/state/helium-fills.log`) — exports `AGENT_BROWSER_CDP`, and hard-fails (exit 1) if the browser never comes up — never silently launching bundled CFT. `--user-data-dir=~/.config/helium-fills` is REQUIRED — without it the singleton hands the launch off to his daily Helium, 9223 never comes up, and the fills profile (login state) collides with the daily profile (port 9222, never touched by fills). `AGENT_BROWSER_HEADED=1` + `AGENT_BROWSER_PIN_TAB=1` ride the workspace entry. Raw CLI from a shell doesn't see the workspace env — use the MCP path or explicit export.

## BrowserOS neo — machine facts

- AUR `browseros-neo-bin` (auto-rolling — tracks upstream `browserclaw/v*` tags on every yay build). Binary `browseros-neo` (alias `browserclaw`); on Hyprland add `--ozone-platform-hint=auto`, fall back to `--ozone-platform=x11`.
- MCP: `browseros-neo` entry in opencode.jsonc, `type: remote`, endpoint `http://127.0.0.1:9011/mcp` (served by the app; config changes hot-apply via `opencode reload`). Health check = curl handshake on `/mcp` + tools/list (25 tools). After a neo restart (e.g. AUR auto-roll relaunch), running opencode sessions hold dead pre-restart MCP connections — session-id churn, "Session not found" — fixed by `opencode reload` or a fresh session.
- Privacy: **NOT hardened — the de-Googling effort was abandoned; the native posthog metrics layer has no opt-out.** Stock neo phones home heavily (component updater, idle Safe Browsing, GCM register, `accounts.google.com/ListAccounts` — do NOT hosts-block that, same host as sign-in); crash reports → Sentry; MCP port binds `0.0.0.0:9011` (LAN-visible, docs claim loopback). Surviving artifacts: desktop override `~/.local/share/applications/browserclaw.desktop` (`--disable-field-trial-config --disable-component-update --disable-crash-reporter --disable-features=OptimizationHints`; XDG-wins over the package copy, survives AUR updates) and pref-seeder `~/dotfiles/browseros-neo/harden-neo.sh [profile-dir]` (Preferences merge w/ backup; neo must be fully closed; seeds `~/.config/browser-claw/Default` + `browser-claw-headless`). `--disable-background-networking` is a no-op on this Chromium.

## Browser harness (browser-use CLI)

- Wired as the `browser-harness` MCP in opencode.jsonc: `uvx browser-use --cli-mcp`, local stdio, 4 tools — `browser_exec` (run Python against the browser; helpers pre-imported: `new_tab/goto_url/page_info/click_at_xy/type_text/js/cdp/wait_for_load/list_tabs/switch_tab/ensure_real_tab/activate_tab`), `browser_screenshot`, `browser_feedback`, `browser_login` (cloud only). Python namespace persists across calls; each call caps at 50 s — `code: ""` resumes and collects the rest. Task-specific helpers go in `$BH_AGENT_WORKSPACE/agent_helpers.py`.
- Drives real Google Chrome (157) over CDP (`chrome://inspect/#remote-debugging` toggle enabled). If the daemon can't attach (Chrome closed, debugging off, no display) it silently falls back to its own temp-profile Chromium — the first `browser_exec` result names which browser it got; always check it.
- Cursor-safety: `new_tab`/`switch_tab` attach background tabs without touching the visible tab (🐴 marker in title; `BH_TAB_MARKER=0` disables); `activate_tab()` is the only visible-tab switch — use only when a page demonstrably pauses rendering while hidden. Chrome's window lives on its own Hyprland workspace.
- Login walls: stop and ask (SSO exception when Chrome is already signed in; still stop for passwords/MFA/consent/account choice). Cloud daemons (`start_remote_daemon`) bill until stopped — against Josh's privacy stance by default.
