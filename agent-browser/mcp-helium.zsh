#!/bin/zsh
# agent-browser MCP wrapper for the job-search workspace (Josh 2026-11-29).
#
# Default every MCP-spawned session to the real Helium (AGENT_BROWSER_CDP).
# Primary path: the fixed CDP port 9222 pinned by ~/dotfiles/helium-wrapper.sh
# (--remote-debugging-port=9222, loopback-only, no per-connection approval
# dialog). webSocketDebuggerUrl carries a GUID that rotates every Helium run,
# so it is read fresh from /json/version at spawn time.
# Fallback path: DevToolsActivePort (chrome://inspect/#remote-debugging
# toggle mode, dynamic port) — kept for the case where Helium was started
# without the wrapper flag.
# Without a working attach path the MCP tools would launch bundled
# Chrome-for-Testing, which has no login state and a bot-flagged fingerprint
# — the exact failure that caused LinkedIn registration walls and GH 428
# silent rejections.
#
# Fail hard when Helium debugging is not available: fills are impossible
# without the real profile, and a silent bundled launch is the failure mode
# we are eliminating. Global MCP entry (dotfiles/opencode/opencode.jsonc)
# stays unchanged — headless/public work keeps bundled CFT elsewhere.

ws_from_json_version() {
  curl -s --max-time 3 http://127.0.0.1:9222/json/version |
    grep -o '"webSocketDebuggerUrl": *"[^"]*"' |
    head -n 1 |
    sed 's/.*"webSocketDebuggerUrl": *"\([^"]*\)".*/\1/'
}

ws=$(ws_from_json_version)
if [[ -n "$ws" ]]; then
  export AGENT_BROWSER_CDP="$ws"
  exec agent-browser "$@"
fi

PORT_FILE="$HOME/.config/net.imput.helium/DevToolsActivePort"

if [[ -r "$PORT_FILE" ]]; then
  port=$(head -n 1 "$PORT_FILE")
  wspath=$(sed -n '2p' "$PORT_FILE")
  if [[ -n "$port" && -n "$wspath" ]] \
     && curl -s --max-time 3 "http://127.0.0.1:${port}/json/version" >/dev/null; then
    export AGENT_BROWSER_CDP="ws://127.0.0.1:${port}${wspath}"
    exec agent-browser "$@"
  fi
fi

print -u2 "opencode-mcp-helium: Helium remote debugging not available (no CDP on 127.0.0.1:9222 and no DevToolsActivePort at $PORT_FILE). Start Helium via ~/.local/bin/helium (wrapper pins --remote-debugging-port=9222), or re-arm the chrome://inspect/#remote-debugging toggle, then retry. Refusing to launch bundled CFT for job fills."
exit 1
