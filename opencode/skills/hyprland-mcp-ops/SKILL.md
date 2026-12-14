---
name: hyprland-mcp-ops
description: >
  Operate and troubleshoot the hyprland-mcp server (source-built stdio MCP
  wrapping hyprctl): build steps, session env inheritance, and the security
  boundary around unlock_screen/exec tools. Load when hyprland MCP tools are
  missing/failing, after pulling the clone, or when touching its opencode.jsonc
  wiring or permissions rules.
---

# hyprland-mcp ops

## Build + wiring

- Source: keanehatescoding/hyprland-mcp, clone `~/git_clones/hyprland-mcp`. No registry package — source build only: `npm install && npm run build` → `build/index.js`; re-run after `git pull`.
- Wired in `~/dotfiles/opencode/opencode.jsonc` (`hyprland` entry), stdio.
- Needs the Hyprland session env (`HYPRLAND_INSTANCE_SIGNATURE`, `WAYLAND_DISPLAY`) — inherited when opencode runs inside the session. Don't hardcode the signature; it rotates per Hyprland session.
- Verified working against Hyprland 0.57.2.

## Tools

80 tools: windows/workspaces/monitors/keybinds, grim+slurp screenshots, notifications, control of hypr* ecosystem daemons (hyprpaper/hypridle/hyprlock/hyprsunset/hyprpicker/hyprlauncher), plus escape hatches `hyprland_dispatch` / `hyprctl_raw` / `exec_cmd` / `exec_raw`.

## Security boundary

- `unlock_screen` bypasses PAM entirely (`pkill -USR1 hyprlock` — no password): access to this server is equivalent to the screen-lock security boundary.
- `unlock_screen`, `exit_hyprland`, and the `exec_*` tools are ask-gated via `permissions` rules in opencode.jsonc (V2 action format `<server>_<tool>`, last matching rule wins). Preserve those rules when editing the config.
