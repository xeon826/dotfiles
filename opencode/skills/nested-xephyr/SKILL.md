---
name: nested-xephyr
description: >
  The nested-browser Xephyr session: a nested X11 + awesome session under
  Hyprland for testing/sandboxing X-only tools. Load when launching,
  debugging, or editing nested-browser, its rc.lua NESTED gates, or when a
  task needs a nested X display.
---

# Nested Xephyr session (nested-browser)

`~/.local/bin/nested-browser` (canonical copy in dotfiles/scripts; supersedes
the removed `~/.local/bin/nested-awesome`) brings up a nested X session under
Hyprland: `Xephyr :2 -screen 1440x920 -resizeable` +
`NESTED=true DISPLAY=:2 awesome`.

- Idempotent and resident: pgrep-guarded; no args = ensure session + status
  line; with args = exec the command inside
  (`env -u WAYLAND_DISPLAY DISPLAY=:2`).
- Teardown: `pkill -x awesome; pkill -x Xephyr`.
- Log: `~/.local/state/nested-browser.log`.
- A default browser and the agent→browser CDP connection are deliberately
  deferred.
- Link entry lives in `install.conf.yaml`.

## rc.lua NESTED gates

Three places honor NESTED:

1. The pre-existing cmds gate (`awesome-copycats/rc.lua:815`).
2. A minimal-wibar branch in `connect_for_each_screen` — taglist/promptbox/
   tasklist/clock/layoutbox only (no battery/ram/cpu/fs/docker/weather/
   mpdarc).
3. `if not nested` gates around the top-level headset/dualsense
   `gears.timer` pollers.

## Window + input behavior

- The Xephyr container is a NORMAL Hyprland window — no special rules; it
  opens/focuses like any app.
- Super key for awesome's Mod4 bindings: focus the Xephyr window and press
  SUPER+F10 (the existing passthrough submap; press again to exit; the
  framework's Super+Alt+F1 VM submap is equivalent; Xephyr's built-in
  ctrl+shift grab is a fallback).

## GL constraints (accepted)

GL inside `:2` is llvmpipe (software): glamor can't drive NVIDIA and the
AMD render node fails amdgpu init (-13). WebGL reports llvmpipe; compositing
runs on CPU. Accepted limitation — don't re-litigate.
