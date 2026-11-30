#!/usr/bin/env bash
# Wrapper for the raw Helium (Chromium fork) binary at /usr/local/bin/helium.
# Upstream Helium reads no flags file (imputnet/helium-linux#152), so
# compatibility flags are pinned here. Dotbot links this to
# ~/.local/bin/helium, which shadows /usr/local/bin/helium because
# ~/.local/bin precedes /usr/local/bin in PATH.
#
# --disable-features=OzoneBubblesUsePlatformWidgets:
#   Browser bubbles (dropdowns, permission prompts) render as separate
#   subsurfaces that don't receive pointer input on Hyprland/Wayland
#   (imputnet/helium-linux#359).
#
# Related Hyprland cursor-shape bugs (not flag-fixable):
#   hyprwm/Hyprland#5836, hyprwm/Hyprland discussions #13328
#
# --remote-debugging-port=9222:
#   Persistent CDP endpoint on the real profile, loopback-only. The
#   chrome://inspect/#remote-debugging toggle instead runs "approval mode"
#   (RemoteDebuggingServerMode::kWithApprovalOnly): every CDP connection
#   pops an "Allow remote debugging?" dialog. The CLI switch runs plain
#   kDefault mode — no per-connection approval. Chrome 136+ blocks the
#   switch on its default user-data-dir, but that check is compiled in
#   only for GOOGLE_CHROME_BRANDING; Helium is Chromium-branding, so the
#   real profile is allowed (verified empirically 2026-11-29). Security
#   tradeoff accepted (Josh): any local process running as this user can
#   drive Helium silently.
exec /usr/local/bin/helium --ozone-platform-hint=auto \
  --remote-debugging-port=9222 \
  --disable-features=OzoneBubblesUsePlatformWidgets "$@"
