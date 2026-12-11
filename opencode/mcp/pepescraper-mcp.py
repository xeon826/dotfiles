"""Thin MCP stdio wrapper around the pepeScraper CLI (JuaanReis/pepeScraper).

The upstream repo is a pure CLI with no MCP support; this exposes its search
as MCP tools by running `main.py` in a subprocess with machine-friendly
config (banner/colors off) injected before import. Output is stdout text:
one `[+] <url> → <title>` line per matching thread.
"""

import asyncio
import json
import re
import sys
from datetime import date

from mcp.server.fastmcp import FastMCP

CLONE_DIR = "/home/dan/git_clones/pepeScraper"
ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
MAX_OUTPUT_CHARS = 60_000
SUBPROCESS_TIMEOUT = 180  # seconds
# Cosmetic lines from the CLI's banner/echo/timing output — not results.
NOISE_RE = re.compile(
    r"^("
    r"[\s_‾\-=]+$"           # separator rules
    r"|\s{2}\$ .*$"          # banner args echo (  $ key : pepe)
    r"|[_\s‾]*pepeScraper v[\d.]+[_\s‾]*$"  # banner title line
    r"|Requests made in .*$"
    r"|Task completed in .*$"
    r")"
)


def _clean_stdout(text: str) -> str:
    lines = [ln for ln in text.splitlines() if ln.strip() and not NOISE_RE.match(ln)]
    return "\n".join(lines)

mcp = FastMCP("pepescraper")


def _bootstrap(argv: list[str], all_boards: bool = False) -> str:
    """Build the -c bootstrap that silences the banner/colors and sets argv.

    sys.argv must be set before `import main`: pepescraper.args calls
    parse_args() at import time and sys.exit()s on validation errors
    (SystemExit in the subprocess, harmless).
    """
    argv_json = json.dumps(argv)
    return (
        "import sys, json\n"
        "import config\n"
        "config.logo = False\n"
        "config.color = False\n"
        "config.auto_update = False\n"
        "config.all_boards = " + ("True" if all_boards else "False") + "\n"
        f"sys.argv = json.loads({argv_json!r})\n"
        "import main\n"
        "main.main()\n"
    )


async def _run_scraper(argv: list[str], all_boards: bool = False) -> str:
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        "-u",
        "-c",
        _bootstrap(argv, all_boards),
        cwd=CLONE_DIR,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout, stderr = await asyncio.wait_for(
            proc.communicate(), timeout=SUBPROCESS_TIMEOUT
        )
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
        return f"[pepescraper] timed out after {SUBPROCESS_TIMEOUT}s"

    out = ANSI_RE.sub("", stdout.decode("utf-8", "replace"))
    out = _clean_stdout(out)
    err = ANSI_RE.sub("", stderr.decode("utf-8", "replace")).strip()
    # tqdm progress and stray logging go to stderr; only surface real errors.
    err_lines = [
        ln for ln in err.splitlines()
        if ln and not ln.startswith(("Scraping", "Downloading", "It/s", "it/s"))
    ]

    if proc.returncode != 0 and not out:
        return f"[pepescraper] exit {proc.returncode}\n{err_lines[-20:] if err_lines else 'no stderr'}"

    parts = [out]
    if err_lines and proc.returncode != 0:
        parts.append("[stderr]\n" + "\n".join(err_lines[-10:]))
    result = "\n".join(parts)
    if len(result) > MAX_OUTPUT_CHARS:
        result = result[:MAX_OUTPUT_CHARS] + f"\n… [truncated, {len(result)} chars total]"
    return result or "[pepescraper] no output (no matches?)"


@mcp.tool()
async def search_4chan(
    keywords: list[str],
    boards: list[str],
    date: str | None = None,
    before: str | None = None,
    after: str | None = None,
    min_replies: int | None = None,
    max_replies: int | None = None,
    op_only: bool = False,
    no_op: bool = False,
    title: bool = False,
    image: bool = False,
    nsfw: bool = False,
    nsfw_title: bool = False,
    threads: int = 3,
) -> str:
    """Search 4chan threads via pepeScraper and return matching thread
    URLs + titles.

    Args:
        keywords: Search terms (matched in post text; title=True restricts to titles).
        boards: Board codes to search, e.g. ["g", "tv"]. Required by the CLI.
        date: Only threads from this date, "YYYY/MM/DD".
        before: Threads before this date, "YYYY/MM/DD".
        after: Threads after this date, "YYYY/MM/DD".
        min_replies: Minimum reply count.
        max_replies: Maximum reply count.
        op_only: Match only opening posts.
        no_op: Exclude opening posts.
        title: Match keywords in thread title only.
        image: Match only threads whose OP has an image.
        nsfw: Include NSFW boards.
        nsfw_title: Don't block titles on NSFW boards.
        threads: Concurrent request workers (default 3; higher = faster, more load).
    """
    argv = ["main.py", "--key", *keywords, "--board", *boards, "--threads", str(threads)]
    for flag, val in (
        ("--date", date), ("--before", before), ("--after", after),
        ("--min-replies", min_replies), ("--max-replies", max_replies),
    ):
        if val is not None:
            argv += [flag, str(val)]
    for flag, on in (
        ("--op-only", op_only), ("--no-op", no_op), ("--title", title),
        ("--image", image), ("--nsfw", nsfw), ("--nsfw-title", nsfw_title),
    ):
        if on:
            argv.append(flag)
    return await _run_scraper(argv)


@mcp.tool()
async def list_boards() -> str:
    """List all 4chan boards (code, title, active/archived status)."""
    return await _run_scraper(["main.py", "--all-boards"], all_boards=True)


if __name__ == "__main__":
    mcp.run()
