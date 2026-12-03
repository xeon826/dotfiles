#!/bin/zsh
# agent-browser MCP wrapper for the job-search workspace — FILLS INSTANCE (Josh 2026-11-30).
#
# Instead of attaching to Josh's daily Helium, this manages a DEDICATED Helium
# instance for fills:
#
#   /usr/local/bin/helium --ozone-platform=x11 \
#     --user-data-dir="$FILLS_DATA_DIR" \
#     --class=form-fill-helium \
#     --remote-debugging-port=9223
#
# The --user-data-dir is REQUIRED (Josh 2026-11-30 — tried removing it, hit
# the singleton live: with daily Helium running, the launch handed off —
# "Opening in existing browser session" ×3 — and 9223 never came up; re-added
# same day). The dedicated data-dir makes it a true second process: it runs
# alongside his daily Helium, and the fills profile carries its own login
# state (one-time ceremony per site; Bitwarden supplies credentials). The
# class lets hypr-custom/rules.lua scope it exactly like bundled CFT:
# special:form-fill silent + no_initial_focus + suppress_event activate — no
# fills window ever grabs Josh's focus. Real Helium branding is kept (vs
# bundled CFT) because Google login walls reject CFT's fingerprint.
#
# X11 (not native Wayland) is pinned because --class reliably sets WM_CLASS
# on X11 and the Hyprland rule matches on it; compat flag
# OzoneBubblesUsePlatformWidgets carried over from helium-wrapper.sh
# (imputnet/helium-linux#359).
#
# Lifecycle: attach if the instance's CDP is already live on 9223; otherwise
# launch it in the background (survives this script via nohup) and wait for
# the endpoint. Fail hard if it never comes up — never silently fall back to
# bundled CFT for job fills (bot-flagged fingerprint, no login state).

FILLS_PORT=9223
FILLS_DATA_DIR="$HOME/.config/helium-fills"
FILLS_LOG="$HOME/.local/state/helium-fills.log"

fills_ws() {
  curl -s --max-time 3 "http://127.0.0.1:${FILLS_PORT}/json/version" |
    grep -o '"webSocketDebuggerUrl": *"[^"]*"' |
    head -n 1 |
    sed 's/.*"webSocketDebuggerUrl": *"\([^"]*\)".*/\1/'
}

ws=$(fills_ws)
if [[ -z "$ws" ]]; then
  nohup /usr/local/bin/helium \
    --ozone-platform=x11 \
    --user-data-dir="$FILLS_DATA_DIR" \
    --class=form-fill-helium \
    --remote-debugging-port=$FILLS_PORT \
    --disable-features=OzoneBubblesUsePlatformWidgets \
    --no-first-run \
    --no-default-browser-check \
    about:blank >>"$FILLS_LOG" 2>&1 &
  disown
  ws=""
  for i in {1..25}; do
    sleep 1
    ws=$(fills_ws)
    [[ -n "$ws" ]] && break
  done
fi

if [[ -z "$ws" ]]; then
  print -u2 "mcp-fills: fills Helium instance failed to come up on 127.0.0.1:${FILLS_PORT} (log: $FILLS_LOG). Refusing to launch bundled CFT for job fills."
  exit 1
fi

export AGENT_BROWSER_CDP="$ws"
# --input-mode human (2026-12-01): session pointer movement = eased/seeded curve
# instead of instant teleport (behavioral detectors + reCAPTCHA v3 weigh pointer
# trails; agent-browser 0.38.1 ships the mode, default was instant; flag has no
# env var). Fills-only wrapper, so every fills session gets it.
exec agent-browser --input-mode human "$@"
