---
name: wl-freeze
description: >
  Operate and troubleshoot wl-freeze (SUPER+P game freeze via SIGSTOP/SIGCONT):
  the dotfiles wrapper (audio resync, ANR suppression, gamescope re-target),
  the gamescope unfreeze crash root cause, and the keybind absolute-path trap.
  Load when SUPER+P freezing fails, game audio goes choppy after unfreeze,
  the ANR Wait/Terminate dialog appears during a freeze, or gamescope games
  crash on unfreeze.
---

# wl-freeze (SUPER+P)

`wl-freeze` (AUR, upstream Zerodya/wl-freeze, renamed from hyprfreeze-git) freezes the active window's process tree via SIGSTOP/SIGCONT. SUPER+P in `hypr-custom/keybinds.lua` (live) + legacy `keybinds.conf`, flags `-a --debug`, log `~/Documents/wl-freeze_output`.

## Keybind absolute-path trap

Keybinds MUST call the wrapper by absolute path (`/home/dan/.local/bin/wl-freeze`) — Hyprland's PATH has no `~/.local/bin`, so a bare `wl-freeze` in a keybind silently resolves to `/usr/bin/wl-freeze` and the wrapper (all fixes below) never runs.

## Wrapper (`~/dotfiles/scripts/wl-freeze`, dotbot-linked to `~/.local/bin`)

- **Audio resync:** unfreezing a Proton/winepulse game wedges its pulse stream — the game's audio *node* lives in the pipewire-pulse server (outside the frozen tree, so the upstream script's `detachAudio` client-pid matcher no-ops), and after SIGCONT pipewire-pulse floods `OVERFLOW channel:0`, leaving game audio permanently choppy with no self-heal (only multi-minute freezes trigger it; 12s doesn't). The wrapper matches `Stream/*` nodes by `application.process.id` /proc-ancestry to the frozen root and destroys+recreates their links on `Resumed` (no kick = flood; kick = 0). `[DEBUG][resync]` lines in the log.
- **ANR suppression:** a SIGSTOPped tree can't answer the compositor's Wayland ping; after `misc:anr_missed_pings` (default 5 ≈ 7.5s) Hyprland pops its Wait/Terminate dialog (Terminate = SIGKILL). ANRManager has no per-pid exemption (v0.57.2), so on `Suspended` the wrapper flips `misc:enable_anr_dialog` off via `hyprctl eval` (0.57 has no `keyword`; value re-read live each tick) and re-enables it on `Resumed` once no tracked freeze remains — pids tracked in `~/.local/state/wl-freeze-anr.pids`, stale pruned. `[DEBUG][anr]` lines.
- **Gamescope re-target:** when the active window is gamescope (`comm` matches `^gamescope`), the wrapper freezes the non-Xwayland child tree (`gamescope -- <cmd>`, e.g. faugus-launcher) via `-p` instead of the full tree. Chosen pid stored in `~/.local/state/wl-freeze-target.pid` so the next toggle resumes it even if focus moved; ANR suppression skipped for re-targeted freezes (compositor stays responsive); audio resync unchanged (pid ancestry from the new root still matches).

## Gamescope: never freeze the full tree

Freezing the full gamescope tree crashes the game on unfreeze: gamescope's internal XWayland exits at SIGCONT (`xwm X11 I/O error → terminate → SIGABRT`, `_XIOError` on `XQueryTree`) and kills both gamescope and the game the same second; no XWayland coredump = fatal-error exit, not a signal; Hyprland's ANR manager is not involved (kills only on explicit Terminate/SIGKILL). Heavy GPU in-flight state at freeze time is the plausible but unproven trigger. The re-target above is the mandatory fix.

Upstream: Zerodya/wl-freeze#21 (audio detachAudio no-op).
