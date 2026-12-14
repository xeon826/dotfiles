---
name: opencode-plugins
description: >
  OpenCode plugins: opencode-time-context (time injection), oh-my-opencode-slim
  (subagent split panes in kitty), opencode-sudo (pkexec rewrite of agent
  sudo). Load when editing/debugging these plugins, opencode.jsonc plugin
  entries, or pane spawn failures.
---

# OpenCode plugins

Shared lifecycle facts: MCP/plugin config changes hot-apply via `opencode
reload`; running sessions keep stale connections (dead MCP bindings,
pre-restart session ids) until reloaded/reopened. `opencode debug config`
without `--standalone` reports the service's startup-time config, stale
after edits.

## opencode-time-context

rooty0/opencode-time-context injects a fresh time-context block (current
time + message timestamps) as a trailing user message on every primary model
request.

- Clone at `~/git_clones/opencode-time-context` (no build; TS sources loaded
  directly), declared in `opencode.jsonc` `plugins` as
  `"file:///home/dan/git_clones/opencode-time-context"`. Server-side only —
  not in `cli.json`. Defaults are model-agnostic; options
  (`includeModels`/`excludeModels`, `timezone`, `historyAnchorsLimit`,
  `maxBlockChars`, `debug`) go in the object form if needed.
- `opencode.jsonc` has BOTH a legacy `"plugin"` array (dcp/
  oh-my-opencode-slim/opencode-browser) and the `"plugins"` array — the
  server merges both; check both when auditing plugin entries.
- Pre-existing unrelated load failures: `opencode-browser` and
  `opencode-session-recall` fail the default-export schema check on v2.4.0.

## oh-my-opencode-slim multiplexer panes
Config `~/.config/opencode/oh-my-opencode-slim.json`:
`"multiplexer": { "type": "auto", "layout": "main-horizontal", "main_pane_size": 60 }`.
On subagent delegation (child session with `parentID`), the OpenCode TUI
opens a split pane (`opencode mini --session <id>` on v2), closing it on
stable-idle/delete. Auto-detect resolves to the **kitty** adapter
(tmux/zellij/herdr/cmux-tui also supported).

- `main-horizontal` is deliberate: opencode lives on the portrait (vertical)
  monitor, so panes open **below** the main pane — kitty maps it to the
  `fat` layout (main full-width on top, panes stacked beneath).
- Kitty prerequisites: `allow_remote_control yes` + `listen_on unix:@mykitty`
  in `~/.config/kitty/kitty.conf` (~line 151) and `KITTY_LISTEN_ON`
  exported to children.
- **Kitten-version gotcha**: slim invokes `kitten` at its PATH hit.
  `~/.local/bin/kitten` must point at the running kitty's kitten
  (pacman `/usr/bin/kitty` 0.51.1), not a stale self-install — 0.39.0
  predates the `--next-to` option slim requires
  (`kitten @ launch … --next-to=id:<win>`) and every spawn fails with
  `no pane: adapter-hard` / "Unknown option: --next-to", retried every 30s.
  `kitten @ ls` works on 0.39, so an `ls` probe does NOT validate the
  adapter. Fix: `ln -sfn /usr/bin/kitten ~/.local/bin/kitten` (no TUI
  restart needed). Upstream slim 3.0.9 still hard-fails this way; filed
  [oh-my-opencode-slim#1987](https://github.com/alvinunreal/oh-my-opencode-slim/issues/1987).
- Adapter requirements: TUI client only (`opencode run`/`mini`/
  `--standalone` produce no panes; shared background service default or
  explicit `--server` supported). Wiring initializes at TUI start, so config
  changes need an OpenCode restart. Optional per-agent filter via
  `multiplexer.agents` (`["*", "!explorer"]` syntax). No standalone tmux
  plugin installed — don't add one alongside (they'd fight over the same
  child sessions).
- Spawn focus suppression: kitty fires an xdg-activation on
  `kitten @ launch` even with `--keep-focus`, and
  `misc:focus_on_activate=true` honored it — a scoped
  `suppress_event = "activate"` window rule for `class kitty` in
  `hypr-custom/rules.lua` blocks app-initiated activation (user-initiated
  focus — clicks, SUPER+O, launcher spawns — unaffected).
- Debugging: kitty panes are invisible to `hyprctl clients` — the pane tree
  is `kitten @ ls`; lifecycle logs to
  `~/.local/share/opencode/log/oh-my-opencode-slim.tui-<ts>-<tui-pid>.log`.## opencode-sudo

`plugins/opencode-sudo` rewrites command-position `sudo` in **agent-typed**
shell commands to `pkexec --disable-internal-agent sudo -n` (policy `ask`
default; toggle file `~/.config/opencode/sudo-policy`, env
`OPENCODE_SUDO_POLICY`, `/sudo on|ask|off`). Consequences:

1. Agent sudo works only while polkit authorizes — with no polkit agent
   running it fails fast with "a password is required" once the auth window
   expires.
2. It never populates sudo's timestamp, so `sudo -n` inside *scripts*
   (invisible to the rewrite) fails — standalone elevated scripts need
   `/etc/sudoers.d` NOPASSWD rules instead.
3. `sudo -n -l` / `sudo -n id` output reflects **root** (via pkexec), not
   the invoking user — don't misread it as a root shell context.
Bypass the rewrite with the full path `/usr/bin/sudo`. The sudoers config
otherwise requires a password (no blanket NOPASSWD).