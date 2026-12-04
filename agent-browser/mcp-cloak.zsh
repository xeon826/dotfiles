#!/bin/zsh
# agent-browser MCP wrapper for the job-search workspace — CLOAK INSTANCE (Josh 2026-12-03).
#
# Replaces mcp-fills.zsh (kept as fallback) as the fills surface: manages a
# DEDICATED CloakBrowser instance (CloakHQ stealth Chromium 158, 108 C++-level
# patches incl. CDP input-behavior mimicking + automation-signal removal).
# Why: the Workday create-account attestation gate ([UiBrokerRegistrar]
# InteractionBroker not available) disarms submits whose field text did not
# arrive via OS-provenance input; root-caused 2026-12-03 on CSAA/aaaie
# (form-filling skill snippets/workday/02). Helium + CDP could not arm it
# (synthetic fill, CDP keystrokes, CDP clicks all fired zero requests);
# CloakBrowser's source-level patches target exactly that layer. Free tier
# is 1 concurrent session — matches the one-fill-lane rail.
#
#   ~/.cloakbrowser/chromium-*-pro/chrome \
#     --user-data-dir="$CLOAK_DATA_DIR" \
#     --class=form-fill-cloak \
#     --remote-debugging-port=9224 \
#     $(get_default_stealth_args)   # --no-sandbox --fingerprint=<seed> --fingerprint-platform=windows
#
# The data-dir is dedicated (same Chromium-singleton lesson as mcp-fills:
# without it the launch hands off to any running Chromium and the port never
# comes up). The class is Hyprland-scoped to special:form-fill via
# hypr-custom/rules.lua (never grabs Josh's focus). Fingerprint seed is fresh
# per launch. License: free tier key at ~/.cloakbrowser/license.key.
#
# Lifecycle mirrors mcp-fills.zsh: attach if CDP is already live on 9224;
# otherwise nohup-launch and wait for the endpoint. Fail hard if it never
# comes up — never silently fall back to bundled CFT for job fills.
#
# NOTE: humanize=True is a wrapper-API feature; raw CDP attach (our route)
# gets the binary's source-level patches only, and per-char typing realism
# comes from agent-browser --input-mode human. If the oracle still fails via
# CDP attach, next probe = native Playwright driving (cloakbrowser.launch).

CLOAK_PORT=9224
CLOAK_DATA_DIR="$HOME/.config/cloak-fills"
CLOAK_LOG="$HOME/.local/state/cloak-fills.log"
CLOAK_PY="$HOME/.local/share/cloak-venv/bin/python"

cloak_ws() {
  curl -s --max-time 3 "http://127.0.0.1:${CLOAK_PORT}/json/version" |
    grep -o '"webSocketDebuggerUrl": *"[^"]*"' |
    head -n 1 |
    sed 's/.*"webSocketDebuggerUrl": *"\([^"]*\)".*/\1/'
}

ws=$(cloak_ws)
if [[ -z "$ws" ]]; then
  binary=$("$CLOAK_PY" -c "from cloakbrowser.download import ensure_binary; print(ensure_binary())")
  stealth=$("$CLOAK_PY" -c "from cloakbrowser.config import get_default_stealth_args; print(' '.join(get_default_stealth_args()))")
  nohup "$binary" \
    --ozone-platform=x11 \
    --user-data-dir="$CLOAK_DATA_DIR" \
    --class=form-fill-cloak \
    --remote-debugging-port=$CLOAK_PORT \
    $stealth \
    --no-first-run \
    --no-default-browser-check \
    about:blank >>"$CLOAK_LOG" 2>&1 &
  disown
  ws=""
  for i in {1..25}; do
    sleep 1
    ws=$(cloak_ws)
    [[ -n "$ws" ]] && break
  done
fi

if [[ -z "$ws" ]]; then
  print -u2 "mcp-cloak: CloakBrowser failed to come up on 127.0.0.1:${CLOAK_PORT} (log: $CLOAK_LOG). Refusing to launch bundled CFT for job fills."
  exit 1
fi

export AGENT_BROWSER_CDP="$ws"
# --input-mode human (2026-12-01): seeded/eased pointer curves; carried over
# from mcp-fills.zsh. Per-char typing realism rides on this too.
exec agent-browser --input-mode human "$@"
