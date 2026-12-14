---
name: pepescraper-mcp
description: >
  Operate and troubleshoot the pepescraper MCP server (local FastMCP wrapper
  around the pepeScraper 4chan search CLI): wrapper design, venv minimal-deps
  rule, import-time argv/sys.exit gotchas, mcp<2 pin, boards.json generation.
  Load when 4chan thread search fails, when changing the wrapper or its venv,
  or when list_boards returns nothing on a fresh clone.
---

# pepescraper-mcp ops

## What it is

pepeScraper (JuaanReis/pepeScraper, clone `~/git_clones/pepeScraper`) is a 4chan thread-search CLI — upstream has NO MCP server (checked both branches). This machine runs a locally written thin FastMCP stdio wrapper; canonical copy `~/dotfiles/opencode/mcp/pepescraper-mcp.py` (versioned here; the clone holds only the venv). Wired as the `pepescraper` entry in opencode.jsonc — no env/secrets.

Tools: `search_4chan` (keywords, boards, date/before/after, min/max replies, op_only/no_op, title, image, nsfw, threads) + `list_boards`. Output lines: `[Board g] → [N results]` + `[+] <url> → <title>` (180s timeout, 60k-char truncation; ANSI-stripped, banner/timing noise filtered).

## Wrapper design

Each call spawns `python -c` in the clone dir that flips `config.logo/color=False` (`all_boards=True` for boards) and sets `sys.argv` **before** `import main` — parse_args runs at import time and `sys.exit()`s on validation errors, so argv must be in place first — then runs `main.main()`.

## Venv rules

The clone's `.venv` (uv, python 3.12) holds the MINIMAL runtime deps: `colorama httpx[http2] orjson tqdm 'mcp<2'`.

- **Never `pip install -r requirements.txt`** — it's a pip-freeze dump (pdm, virtualenv, pdm-backend bloat).
- `httpx[http2]` is required: the scraper hardcodes `Client(http2=True)`; plain `httpx` fails with `ImportError: h2 missing`.
- `mcp<2` pinned: mcp 2.x renamed `FastMCP` → `MCPServer`, breaking the wrapper's v1 import.

## Fresh clone

`data/boards.json` is gitignored upstream and generated at runtime — run one search before `list_boards` works.
