#!/bin/zsh
# agent-browser MCP wrapper for the job-search workspace (Josh 2026-11-29).
#
# Default every MCP-spawned session to the real Helium (AGENT_BROWSER_CDP),
# read fresh from DevToolsActivePort at spawn time — the port is dynamic in
# toggle mode, so it cannot live in a static config. Without this wrapper the
# MCP tools launch bundled Chrome-for-Testing, which has no login state and a
# bot-flagged fingerprint — the exact failure that caused LinkedIn
# registration walls and GH 428 silent rejections.
#
# Fail hard when Helium debugging is not armed: fills are impossible without
# the real profile, and a silent bundled launch is the failure mode we are
# eliminating. Global MCP entry (dotfiles/opencode/opencode.jsonc) stays
# unchanged — headless/public work keeps bundled CFT elsewhere.

PORT_FILE="$HOME/.config/net.imput.helium/DevToolsActivePort"

if [[ -r "$PORT_FILE" ]]; then
  port=$(head -n 1 "$PORT_FILE")
  wspath=$(sed -n '2p' "$PORT_FILE")
  if [[ -n "$port" && -n "$wspath" ]]; then
    export AGENT_BROWSER_CDP="ws://127.0.0.1:${port}${wspath}"
    exec agent-browser "$@"
  fi
fi

print -u2 "opencode-mcp-helium: Helium remote debugging not armed (no DevToolsActivePort at $PORT_FILE). Open chrome://inspect/#remote-debugging in Helium, re-arm the toggle, then retry. Refusing to launch bundled CFT for job fills."
exit 1
