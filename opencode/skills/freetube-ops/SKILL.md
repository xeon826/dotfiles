---
name: freetube-ops
description: >
  Operate and troubleshoot FreeTube on this machine: IPv4-only netns (freetube4)
  design, launch chain, systemd unit + sudoers elevation, nedb settings.db
  editing rules, and the updater. Load when FreeTube won't launch, YouTube
  rate-limits/bans again, netns/unit/sudoers needs changes, or settings.db
  must be edited.
---

# FreeTube ops (IPv4-only netns)

## Why the netns

YouTube rate-limits/bans IPv6 addresses for logged-out API clients (FreeTubeApp/FreeTube#7906); residential IPv4 is unaffected. Netns `freetube4` (veth 10.77.0.1/30 ↔ 10.77.0.2/30, NAT out `eno1`, IPv6 sysctls disabled inside) scopes the fix to FreeTube only.

## Layout

- App: `~/.local/opt/freetube` (manually extracted deb).
- Launch chain: `~/.local/bin/freetube` → `sudo -n /usr/local/sbin/freetube4-launch` (fixed root helper: enters netns `freetube4`, injects display env, drops privileges via setpriv) → app with `--ozone-platform=x11`.
- Persistence: `/etc/systemd/system/freetube4-netns.service` (enabled) runs idempotent `/usr/local/sbin/freetube4-netns.sh up` at boot; the wrapper auto-creates the netns if missing.
- Elevation: `/etc/sudoers.d/freetube-netns` grants NOPASSWD for exactly those two scripts. Sudoers is required because opencode plugin elevation can't reach runtime sudo inside scripts.
- Canonical copies of all seven pieces (wrapper, updater, desktop file, launch helper, netns script, system unit, sudoers rule) live in `~/dotfiles/freetube/`, installed by `./install`: dotbot links the user-level trio into `~/.local/bin` + `~/.local/share/applications`; one sudo shell step does `/usr/local/sbin` + `/etc` installs, `visudo` check, and `systemctl enable --now`.

## settings.db editing rules

`~/.config/FreeTube/settings.db` is **nedb**: newline-delimited JSON, `{"_id":…,"value":…}`, last doc wins. Edit ONLY with the app closed. Current posture: Tor proxy disabled (`useProxy:false` — Tor exits get banned by YouTube almost immediately), RSS subscription fetch (`useRss:true`) and API fallback (`backendFallback:true`) enabled; pre-edit backup at `settings.db.bak-20261118`.

## Updater

`~/.local/bin/freetube-update` swaps dirs and keeps one `.prev` generation; handles a fresh machine (no existing `~/.local/opt/freetube`). User data (`~/.config/FreeTube/*.db`) migrates by manual copy.
