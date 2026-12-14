---
name: pacman-ii-repo
description: >
  Local pacman repo [illogical-impulse] serving dots-hyprland rice packages:
  file:// repo in /etc/pacman.conf, the ii-repo-sync.sh re-sync/adopt flow,
  makepkg !debug OPTIONS rule, and package-ownership migration after
  installer re-runs. Load when building/installing dots-hyprland packages,
  fixing foreign-package ownership, or after pacman/makepkg upgrades.
---

# Pacman — local illogical-impulse repo

## Repo

- The dots-hyprland rice packages are not in AUR and upstream ships no binary repo; they are served by a local pacman repo `[illogical-impulse]` in `/etc/pacman.conf`: `Server = file:///home/dan/.local/share/pacman/ii-repo`, `SigLevel = Optional TrustAll`.
- file:// repos serve payload archives from the Server dir — built archives must be **copied there**, not just repo-added.
- Source of truth: `~/git_clones/dots-hyprland` (upstream end-4, packaging in `sdata/dist-arch/`).
- NOT `~/.cache/dots-hyprland` — that is the installer's AGS-era checkout of the sh1zicus fork (force-pushed remote). Its only unique content was the legacy ags/gnome/gtk PKGBUILDs; those packages are removed as vestigial (rice is quickshell-era, `~/.config/quickshell/ii`).

## Re-sync / adopt

- Run `~/dotfiles/scripts/ii-repo-sync.sh`: pull → makepkg → repo-add → cp → `pacman -Sy` adopt.
- No `--needed`: it would skip equal-version foreign installs and never migrate ownership.
- Re-run after re-running the dots-hyprland installer — its `makepkg -si` re-foreignizes every package.

## makepkg OPTIONS rule

- `/etc/makepkg.conf` OPTIONS keeps `debug`→`!debug` so local/AUR builds don't emit `-debug` split packages — recheck the file after pacman/makepkg upgrades (it was once reverted to `debug` by a non-default change).
- `ruby-debug` stays installed (required by ruby-bundled-gems).
