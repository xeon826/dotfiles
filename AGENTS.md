# dotfiles (repo root)

Machine-level setup notes that are not tied to a specific tool's config
directory. Per-tool notes live in the `AGENTS.md` next to that tool's
directory (e.g. `opencode/AGENTS.md`, `hypr-custom/AGENTS.md`).

## wl-freeze — game freeze utility (SUPER+P)

`wl-freeze` (AUR, upstream Zerodya/wl-freeze, 2026-12-03; renamed from hyprfreeze-git) freezes the active window's process tree via SIGSTOP/SIGCONT: SUPER+P in `hypr-custom/keybinds.lua` (live) + legacy `keybinds.conf`, flags `-a --debug`, log `~/Documents/wl-freeze_output`.

**Keybinds must call the wrapper by absolute path (`/home/dan/.local/bin/wl-freeze`) — Hyprland's PATH has no `~/.local/bin`, so a bare `wl-freeze` in a keybind silently resolves to `/usr/bin/wl-freeze` and the wrapper never runs (hit 2026-12-11: the whole audio fix was inactive on the keybind path for hours before this was caught).**

### Wrapper (`~/dotfiles/scripts/wl-freeze`, dotbot-linked to `~/.local/bin`)

- **Audio resync:** unfreezing a Proton/winepulse game wedges its pulse stream — the game's audio *node* lives in the pipewire-pulse server (outside the frozen tree, so the real script's `detachAudio` client-pid matcher no-ops), and after SIGCONT pipewire-pulse floods `OVERFLOW channel:0`, making game audio permanently choppy with no self-heal; only multi-minute freezes trigger it (12s doesn't). The wrapper matches `Stream/*` nodes by `application.process.id` /proc-ancestry to the frozen root and destroys+recreates their links on `Resumed` (A/B-validated: no kick = flood, kick = 0). `[DEBUG][resync]` lines in the log.
- **ANR suppression:** a SIGSTOPped tree can't answer the compositor's Wayland ping; after `misc:anr_missed_pings` (default 5 ≈ 7.5s) Hyprland pops its Wait/Terminate dialog (Terminate = SIGKILL). ANRManager has no per-pid exemption (verified @ v0.57.2), so on `Suspended` the wrapper flips `misc:enable_anr_dialog` off via `hyprctl eval` (0.57 has no `keyword`; the value is re-read live each tick) and re-enables it on `Resumed` once no tracked freeze remains — pids in `~/.local/state/wl-freeze-anr.pids`, stale pruned. `[DEBUG][anr]` lines.
- **Gamescope re-target:** when the active window is gamescope (`comm` matches `^gamescope`), the wrapper freezes the non-Xwayland child tree (`gamescope -- <cmd>`, e.g. faugus-launcher) via `-p` instead of the full tree. Chosen pid stored in `~/.local/state/wl-freeze-target.pid` so the next toggle resumes it even if focus moved; ANR suppression is skipped for re-targeted freezes (compositor stays responsive); audio resync unchanged (pid ancestry from the new root still matches).

### Gamescope crash root cause (2026-12-11)

Freezing Onimusha (faugus → `gamescope -- faugus-launcher` → Proton-GE) crashed the game on unfreeze 2/2 (both rainy-session freezes; heavy GPU in-flight state at freeze time is the plausible but unproven trigger). Coredumps: gamescope and the game aborted the same second via `_XIOError` on `XQueryTree` — gamescope's internal XWayland exits at SIGCONT and kills both X clients (known gamescope failure mode: "xwm X11 I/O error → terminate → SIGABRT"; no XWayland coredump = fatal-error exit, not a signal; Hyprland's ANR manager exonerated — kills only on explicit Terminate/SIGKILL). The re-target above is the fix.

Upstream: Zerodya/wl-freeze#21 (audio detachAudio no-op).
