---
name: libreoffice-mcp
description: >
  LibreOffice MCP server (libre-office-mcp) machine facts: local Docker image
  build, /data mount rule for document paths, atomic no-undo saves, per-session
  container lifecycle, and optional CLI args. Load when editing documents via
  the LibreOffice MCP, hitting path errors, or after updating the clone.
---

# LibreOffice MCP — libre-office-mcp

- harshithb3304/libre-office-mcp; clone `~/git_clones/libre-office-mcp`. Drives LibreOffice headless over UNO: `writer_*`/`calc_*`/`impress_*` + `office_*` core tools (~156 total). Image runs LO 24.2.7.2.
- No registry image — build locally and rebuild after `git pull` in the clone:
  `docker build -t libreoffice-mcp ~/git_clones/libre-office-mcp`
- opencode.jsonc runs it per-session stdio (`docker run -i --rm`, never `-t`) with workspace `~/libreoffice-mcp` mounted as `/data`.
- **/data rule**: that folder is the ONLY thing the container sees — documents must be copied (or created) there, and all tool paths are `/data/...` or relative.
- Every edit saves to the file immediately and atomically with no undo — confirm before deletes/replaces.
- Container dies with the opencode session; in-memory state (e.g. an open doc's theme choice) does not persist across sessions.
- Optional CLI args after the image name: `--apps writer,calc`, `--read-only`, `--include/--exclude "pattern"`, `tools` to list tools.
- Config changes to MCP entries hot-apply via `opencode reload`.
