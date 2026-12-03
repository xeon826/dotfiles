#!/usr/bin/env bash
# Rebuild illogical-impulse packages from upstream dots-hyprland into the local
# pacman repo and re-adopt them (foreign -> repo-owned).
#
# Why this exists: the dots-hyprland rice's packages are not in AUR and upstream
# ships no binary repo, so they are built locally and stay "foreign" forever
# (yay prints a "Packages not in AUR" block for each). The [illogical-impulse]
# repo section in /etc/pacman.conf (file://, SigLevel = Optional TrustAll)
# keeps them pacman/yay-managed instead.
#
# Re-run after:
#   - re-running the dots-hyprland installer (it installs via makepkg -si,
#     which re-foreignizes every package)
#   - upstream PKGBUILD changes you want to pick up
#
# Source of truth: ~/git_clones/dots-hyprland (end-4/dots-hyprland upstream);
# packaging lives in sdata/dist-arch/. Built archives are COPIED into the repo
# dir because a file:// pacman repo serves payloads relative to Server.
set -euo pipefail

SRC="$HOME/git_clones/dots-hyprland"
REPO_DIR="$HOME/.local/share/pacman/ii-repo"
DB="$REPO_DIR/illogical-impulse.db.tar.gz"
PKGS=(illogical-impulse-audio illogical-impulse-backlight illogical-impulse-basic
      illogical-impulse-bibata-modern-classic-bin illogical-impulse-fonts-themes
      illogical-impulse-microtex-git illogical-impulse-portal illogical-impulse-python
      illogical-impulse-screencapture illogical-impulse-widgets)

step() { printf '\n==> %s\n' "$*"; }

step "Pulling upstream dots-hyprland"
git -C "$SRC" pull --ff-only

step "Building packages (sdata/dist-arch)"
cd "$SRC/sdata/dist-arch"
declare -a pkg_files=()
for d in "${PKGS[@]}"; do
    wanted=$( (cd "$d" && makepkg --packagelist | sed 's|^\./||' | grep -v -- '-debug-') )
    missing=0
    for w in $wanted; do [[ -f "$d/$w" ]] || missing=1; done
    if ((missing)); then
        step "Building $d"
        (cd "$d" && makepkg --noconfirm)
    else
        echo "$d: up to date"
    fi
    for w in $wanted; do pkg_files+=("$d/$w"); done
done

step "Updating local repo ($DB)"
mkdir -p "$REPO_DIR"
repo-add "$DB" "${pkg_files[@]}"
cp -f "${pkg_files[@]}" "$REPO_DIR/"

step "Adopting packages (foreign -> repo)"
# no --needed: it would skip equal-version foreign installs and never migrate ownership
sudo pacman -Sy "${PKGS[@]}"

echo "Done. Local repo DB: $DB"
