---
name: vnc-mcp-ops
description: >
  Operate and troubleshoot the vnc-mcp server (local fork Docker image) for
  remote-desktop control over VNC: image rebuilds, stale-framebuffer doctrine,
  reconnect_vnc usage, clipboard workflow, pyvnc fork pin, OCR bbox aiming,
  and the local wayvnc distinction. Load when VNC tools return stale/empty
  frames, for guest clipboard/text entry, or when changing vnc-mcp/pyvnc
  source or wiring.
---

# vnc-mcp ops (local fork build)

## Setup

- Fork `xeon826/vnc-mcp` (of regulad/vnc-mcp; all work merged to `master` and pushed; upstream → `upstream` remote), clone `~/git_clones/vnc-mcp` on `master`. Runs as local Docker image `vnc-mcp:local`; rebuild after source changes with `docker build -t vnc-mcp:local ~/git_clones/vnc-mcp` — **no `--pull=always`** (fetches a nonexistent tag from Docker Hub). Wired in `~/dotfiles/opencode/opencode.jsonc` (`vnc` entry).
- Target: LAN VNC server `<lan-vnc-host>:5900` (RFB 3.8, auth types [VNC, Tight], classic VNC auth single password; pushes NOTHING unsolicited).
- MCP command is a `zsh -c` wrapper that sources `~/.zsh_api_keys` before `exec docker run … -e VNCMCP_PASSWORD` — MCP spawns inherit the SERVER env, not the terminal's; a `{env:...}` indirection does not work here.
- Not on PyPI — Docker or `poetry install` from source only. Tests fully mocked: `poetry run pytest` (no network). Local Poetry venv is `vnc-mcp-j2wXi0nK-py3.12` (system default poetry's py3.13 venv is broken — missing libpython3.13.so).

## Fork capabilities (26 tools)

pyvnc pinned to our fork `xeon826/pyvnc` (capture-staleness/clipboard work at `main` @ `5cd7be75a6ca`; vnc-mcp's pin points here, not regulad; PR pending on branch `capture-staleness`): RFC 6143 fixes, 32-bit-depth interop, Apple/ARD auth (SUPPORTED, contrary to old upstream docs), stalled-update retry ×3 (2s waits) then returns `last_capture_stale=True` + WARNING, public `reconnect()`, ServerCutText storage, `ClientCutText`. mcp 2.3 (`MCPServer`, sync handlers auto-threaded); OCR = rapidocr 3.10 + onnxruntime CPU; logging to stderr (`VNCMCP_LOG_LEVEL` env or `--log-level`, default INFO — tool calls/connect outcomes land in `~/.local/share/opencode/log/opencode.log`). Lazy connect on first tool call (unreachable server → tool error, not server death). No get_cursor_position (RFB doesn't report server-side pointer).

## Stale-frame doctrine

- Old upstream ghcr image (pyvnc `943b576`) desyncs permanently on one bad read (byte-skips unknown messages without length info) — reads return stale/empty frames while input still works. The fork raises + auto-reconnects instead and resyncs. Never go back to the ghcr image.
- Resync WARNINGs ("unnegotiated encoding", listener teardown) in the opencode log are expected after reconnects — investigate only if churning repeatedly.
- Capture output markers: `[stale] … retry or call reconnect_vnc` → retry once, then `reconnect_vnc` (absorbs the queued post-reconnect damage frame internally). `[input-pending]` = frame parsed before the latest input — re-capture.
- Diagnostics in the clone: `scripts/repro_framebuffer.py` (capture-duration/hash soak — ~0.3s = fresh, ~10s = swallowed timeout) and `scripts/probe_rfb.py` (raw-wire probe).

## Workflow

- OCR tools return normalized bboxes `[x0,y0,x1,y1] text` — aim clicks from them directly instead of capturing images (saves input tokens).
- Long console output: `command | clip` in the guest console → `get_clipboard` reads it exactly, no OCR. Long/special-char text in: `set_clipboard` + Ctrl+V, lossless.
- Image tools take `max_dimension` + `format png|jpeg`.

## Local wayvnc distinction

A local wayvnc runs on this machine (0.0.0.0:5900, output DP-3, unauthenticated) — unrelated to the MCP target `<lan-vnc-host>`.
