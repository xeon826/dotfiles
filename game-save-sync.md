# Game save sync — syncthing mesh (desktop ↔ Steam Deck ↔ phone)

Set up this cycle. Steam-cloud-style save sync for faugus-launched games with no cloud service involved: one syncthing folder shared by three devices, plus per-game symlinks from each faugus prefix into that folder. Saves sync continuously; the always-on phone intermediates the "play on A, power off, boot B" handoff.

## Architecture

| Device | Syncthing | Game-saves folder |
|---|---|---|
| Desktop (ryzen) | native syncthing, user service, config `~/.local/state/syncthing/` | `/mnt/extremessd/game-saves` |
| Steam Deck | SyncThingy flatpak (`com.github.zocker_160.SyncThingy`), config `~/.var/app/com.github.zocker_160.SyncThingy/.local/state/syncthing/` | `~/game-saves` |
| Phone (S25) | Syncthing Fork, doze-whitelisted | `/storage/emulated/0/syncthing/game-saves` |

- Syncthing folder ID: `ktivv-xlrpb` ("game-saves"), shared by all three devices.
- Deck device ID `P2MRX3F-…`, desktop `DY4FCVM-…`, phone `IGOAYXR-…` (older IDs `5EGPEZB…`/`AF35M3L…` in the configs are dead pre-reinstall entries).
- The phone is the intermediary: it always has the latest saves, so "PC off before Deck on" (or the reverse) still hands off correctly.
- Deck syncthing survives SteamOS updates because it is a flatpak; it is reached over ssh as `deck@steamdeck.local` (mDNS — use its LAN IP if resolution flakes) or `deck@<deck-lan-ip>`.

## Save-location reality (Goldberg/GSE emu)

Steamrip copies ship the Goldberg Steam Emu. The **authoritative save** is the emu's Steam-Cloud mirror inside the prefix:

```
<prefix>/drive_c/users/steamuser/AppData/Roaming/GSE Saves/<appid>/remote/win64_save/
```

`GSE Saves/settings/` also carries the emu identity — sync the **whole `GSE Saves` dir**, not just save files, or a freshly built prefix generates a new identity and the game treats existing saves as not its own.

The game additionally writes rolling backups to `Documents/CAPCOM/<Game>/backup/` (`data001.bin-N`). Those are secondary, but worth syncing too.

Rule: never sync a whole Proton prefix (`system.reg`, shadercache, etc.) — only the save dirs, symlinked into place.

## What was wired (Onimusha: Way of the Sword — first game)

Synced folder layout: `game-saves/OnimushaWotS/` containing `GSE-Saves/` (moved from the desktop prefix) and `backup/` (the Documents ring).

Desktop (prefix `/mnt/extremessd/faugus/onimusha`):

```
…/drive_c/users/steamuser/AppData/Roaming/GSE Saves        → /mnt/extremessd/game-saves/OnimushaWotS/GSE-Saves
…/drive_c/users/steamuser/Documents/CAPCOM/OnimushaWotS    → /mnt/extremessd/game-saves/OnimushaWotS
```

Steam Deck (prefix `/home/deck/Faugus/onimusha`): the same two symlinks, targets `/home/deck/game-saves/OnimushaWotS/…`.

Game itself: rsynced to `/home/deck/Games/Onimusha.Way.of.the.Sword/` (56 GB); faugus entry on the Deck: exe `…/Onimusha.Way.of.the.Sword/OnimushaWotS.exe`, prefix `/home/deck/Faugus/onimusha`, runner Proton-GE Latest.

Gotchas learned:

- Nested prefixes happen two ways: faugus 1.11.4's add-game flow may create a per-game dir (`<prefix>/wots`), and certain wine/umu versions create their own `pfx/` subdir inside the chosen prefix (`pfx → .` is symlinked, so `<prefix>/pfx/drive_c/…` resolves to `<prefix>/drive_c/…`). Either way, the prefix field must point directly at the dir that has `drive_c` at its root.
- Before a large rsync to the Deck, mask suspend first (`sudo systemctl mask --now sleep.target suspend.target`), unmask after — the Deck re-suspends ~20 s after WoL wake otherwise.
- DELTARUNE is Deck-only and deliberately not in this folder; it keeps its own legacy syncthing folder pair (`deltarune-saves`).

## Save-location lookup (ludusavi manifest)

`game-saves-find` (`~/dotfiles/scripts/game-saves-find`, symlinked to `~/.local/bin`, desktop only) resolves a game's save dirs from the [ludusavi manifest](https://github.com/mtkennerly/ludusavi-manifest) (crowd-sourced from PCGamingWiki) and prints the proposed move+symlink wiring. Lookup only — it never touches anything.

```
game-saves-find "Onimusha: Way of the Sword"            # exact manifest name
game-saves-find --steam-id 2638890                      # by appid
game-saves-find --prefix /mnt/extremessd/faugus/x ...   # skip prefix autodetect
```

Placeholder → prefix mapping (`<prefix>/drive_c/users/steamuser/` unless noted):

| manifest placeholder | prefix path |
|---|---|
| `<root>/userdata/<storeUserId>/<appid>/remote/…` | `AppData/Roaming/GSE Saves/` — whole dir (GSE mirrors Steam Cloud there; `settings/` = emu identity) |
| `<winAppData>` | `AppData/Roaming` |
| `<winLocalAppData>` | `AppData/Local` |
| `<winLocalAppDataLow>` | `AppData/LocalLow` |
| `<winDocuments>` | `Documents` |
| `<home>` / `<savedGames>` | user root / `Saved Games` |
| `<storeUserId>` | `*` (glob) |

Caveats:

- Don't use `ludusavi find` / `ludusavi backup` for this on Linux: both drop `os: windows`/store-gated entries and know nothing about GSE Saves, so they return nothing usable (verified this cycle via `find --api` and `backup --preview --api --wine-prefix` against the Onimusha prefix).
- The manifest is crowd-sourced and misses secondary backup rings (e.g. Onimusha's `Documents/CAPCOM/OnimushaWotS/`) — the script prints manual sweep commands; always run them before wiring.
- `registry:` entries are not symlink-syncable; the script lists them for manual handling.
- A game missing from the manifest can be added as a custom entry in ludusavi's config (GUI → custom games); `manifest show` includes custom entries, so the script picks it up.

The script is python3 (stdlib only) because system jq 1.8.2-1's `to_entries` builtin returns null on objects — don't port it to jq.

## Adding another game (runbook)

1. Install and launch the game once via faugus on the desktop so the prefix and first save exist. Close the game (verify with `pgrep -f <Game>.exe`).
2. Resolve save locations: `game-saves-find "<Game>" --steam-id <appid>` (see "Save-location lookup" above) — prints the exact dirs to move, flags which exist in the prefix, and emits manual-sweep commands for what the manifest misses. Cross-check the appid with `<gamedir>/steam_appid.txt`, and run the sweep commands (backup rings like `Documents/CAPCOM/<Game>/` never show up in the manifest).
3. Move each save dir into `/mnt/extremessd/game-saves/<Game>/` (keep sub-structure, e.g. `GSE-Saves/`), then symlink each original location back to the moved copy.
4. Confirm syncthing propagates `game-saves/<Game>/` to the Deck and phone (`ls ~/game-saves/<Game>/` on the Deck).
5. On the Deck, symlink each save location inside its prefix to the synced copy (`mkdir -p` the parent chain first).
6. Optional: copy the game install to the Deck (`rsync -a <game>/ deck@steamdeck.local:<target>/`) and add the faugus entry there (prefix = dir with `drive_c` at its root).
7. Test the loop: launch on Deck → CONTINUE shows your progress → save → confirm the file's mtime updates and syncs back to the desktop.

## Ops notes

- Big rsync to the Deck: mask suspend first, unmask after, or the Deck drops off the network mid-copy.
- Deck ssh by mDNS can flap; fall back to its LAN IP. If the Deck's power button only blanks the screen without sleeping, `sleep.target`/`suspend.target` are still masked from a sync session — `sudo systemctl unmask sleep.target suspend.target` fixes it.
- Tailscale is deliberately not installed on the Deck (home LAN + phone intermediary covers the use case). Add it (static binary + systemd unit, not flatpak) only if away-from-home sync is ever wanted.
- Cleanup candidates: stale syncthing device entries (`5EGPEZB…` on desktop+deck, `AF35M3L…` on deck) and the orphan `onimusha/wots/` prefix dir on the Deck — both harmless, both removable.
