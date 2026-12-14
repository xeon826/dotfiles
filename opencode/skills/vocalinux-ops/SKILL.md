---
name: vocalinux-ops
description: >
  Operate and troubleshoot Vocalinux voice dictation on this machine: systemd
  unit lifecycle, wlcopy-stdin patch reapply after upgrades, mic/VAD fixes,
  PipeWire audio wedge diagnosis, custom dictionary/corrections, remote
  hotkeys, py-spy diagnostics. Load when dictation fails, paste injects stale
  clipboard content, mic needs loud speech, after AUR upgrades, or when
  touching vocalinux config/unit.
---

# Vocalinux ops

Package: AUR `vocalinux 0.19.0-1` (upstream VocaHQ/vocalinux). The old Pa_Terminate hang is fixed upstream in 0.19.0 (#1076) — no local patch needed for it.

## Runtime unit

- `vocalinux.service` systemd **user** unit: canonical `~/dotfiles/systemd/vocalinux.service` (dotbot-linked), `WantedBy=graphical-session.target`, `--start-minimized`, `Restart=on-failure`. Logs: `journalctl --user -u vocalinux`.
- systemd is the SOLE autostart. No XDG `~/.config/autostart/vocalinux.desktop`, no `execs.lua` line — any second instance loses the singleton flock race (`~/.local/share/vocalinux/instance.lock`) and crash-loops every 3s with "Another instance of Vocalinux is already running".
- Restart after any wedge heal or config/dictionary change: `systemctl --user restart vocalinux`.

## wlcopy-stdin patch

`~/dotfiles/vocalinux/wlcopy-stdin.patch` (vocalinux 0.19.0, upstream VocaHQ/vocalinux#1104): `_run_clipboard_command` feeds wl-copy via stdin instead of argv. Argument mode breaks on dictations starting with `-` (wl-copy parses the dash as an option, exits 1); one failure permanently poisons `_clipboard_tool_health`, silently demoting all injection copies to xclip (X11 clipboard) → ydotool pastes stale content in native Wayland windows while recognition stays correct.

- Journal signature: injections flip "Text copied to clipboard using wl-copy" → "... using xclip" after a lone "wl-copy failed: ... invalid option" WARNING. Per-session fix = unit restart (clears in-memory cache).
- Reapply after AUR upgrades: `sudo patch -p1 -d /usr/lib/python3.14/site-packages < ~/dotfiles/vocalinux/wlcopy-stdin.patch` (rollback: same + `-R`).

## Mic / VAD

"Have to yell to be recognized" = Silero VAD silently fell back to raw-amplitude detection because `python-onnxruntime` is missing — in push_to_talk the whole utterance drops if VAD never flags speech. Fix state: `python-onnxruntime-cuda` installed + `vad_sensitivity: 5` in `~/.config/vocalinux/config.json` + unit restart. Verify via journal line "Using Silero neural VAD".

## Custom dictionary

- Recognition bias: `~/.config/vocalinux/dictionary.txt`, one term per line, feeds the whisper.cpp initial prompt.
- Deterministic fixes: `~/.config/vocalinux/custom-dictionary-corrections.json` — `{"version":1,"corrections":[{"heard","replacement"}]}`; word-boundary aware, case-insensitive, longer phrases win ("key pass"→KeePass leaves "key passphrase" alone). Rules correct mishearings mined from dictated OpenCode messages (`~/.local/share/opencode/opencode.db`: `session_message`/`session_part` recent, `message`/`part` pre-Oct) — e.g. Quinn Flash→qwen-flash, gwall→gwal, key pass→KeePass, Ever OS→EverOS, Hyperland→Hyprland, browser OS→BrowserOS, cebras→Cerebras, marketting→marketing.
- Edits apply on unit restart. Vocalinux persists nothing on disk (`history.persist: false`).

## PipeWire data-plane wedge

Signature: control plane fine (pactl/pw-cli instant, services active, no D-state threads) but new playback hangs forever (`paplay` never completes), mpd logs "Decoder is too slow; playing silence", open capture (vocalinux) gets zero data from a suspended source. Tell: repeating `spa.audioconvert: out of buffers` in pipewire's journal.

Fix: SIGKILL the stuck client (vocalinux often needs SIGKILL), then `systemctl --user restart pipewire pipewire-pulse wireplumber`; verify with a timed `paplay` of a generated sine wav (~duration = healthy). If it recurs, suspect AudioRelay virtual devices (config-created, persist across restarts) or USB-reset the Arctis via sysfs `authorized`. PortAudio now uses native ALSA (no JACK server after jack2 swap); the old Pa_Terminate wedge died inside `jack_deactivate` via the pipewire-jack bridge — if the near-daily lone `out of buffers` line returns, the jack bridge came back.

## Remote hotkeys

wayvnc/WLVNcc keystrokes arrive via `zwp_virtual_keyboard` at the compositor and bypass evdev, so the internal evdev grab (toggle `alt+leftbracket`) never fires remotely. Remote path: bare `F12` compositor bind in `~/dotfiles/hypr-custom/keybinds.lua` → `vocalinux --toggle` (D-Bus; also `--start`/`--stop`). Internal hotkey still works on the physical keyboard.

## Diagnostics

Live hang dump: `~/.local/bin/py-spy dump --pid <pid> --native`, elevated as `pkexec --disable-internal-agent env "PATH=$HOME/.local/bin:/usr/bin" py-spy dump --pid <pid> --native`.
