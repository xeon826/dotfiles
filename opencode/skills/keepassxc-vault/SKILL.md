---
name: keepassxc-vault
description: >
  KeePassXC vault access via keepassxc-mcp. Load when retrieving credentials/
  TOTP, storing or generating passwords, troubleshooting the MCP connection
  (missing tools, socket not found, association), or handling bulk secrets.
---

# KeePassXC — keepassxc-mcp

## Install & wiring

- Server: tuaris/keepassxc-mcp v0.2.3 (clone `~/git_clones/keepassxc-mcp`,
  installed as a uv tool: `uv tool install ~/git_clones/keepassxc-mcp
  --python 3.12`; re-run with `--force` after `git pull`; pynacl needs ≤3.13
  wheels, not the system 3.14).
- Socket: opencode.jsonc sets
  `KEEPASSXC_SOCKET=/run/user/1000/app/org.keepassxc.KeePassXC/org.keepassxc.KeePassXC.BrowserServer`
  — KeePassXC 2.8 (pacman package, **not** Flatpak despite the `app/<id>`-style
  runtime dir) names the socket that, and the server's auto-detect only probes
  legacy `kpxc_server` paths. The top-level compat symlink
  `/run/user/1000/org.keepassxc.KeePassXC.BrowserServer` only exists after
  keepassxc-proxy has run — never rely on it.
- Connection failure mode: if KeePassXC isn't running at spawn/reload time
  (BrowserServer socket absent), keepassxc tools silently vanish from the
  session tool catalog with no surfaced error. Fix: start KeePassXC, then
  `opencode reload`.

## Database & association

- DB must be unlocked in the GUI: `~/Passwords.kdbx`, keyfile
  `~/Documents/keyfile.keyx` — otherwise calls fail.
- Associated as identity "keepassxc-mcp" (persists at
  `~/.local/share/keepassxc-mcp/identity.json`, 0600; visible in KeePassXC
  Settings → Browser Integration next to the Chrome entry). Delete that file to
  force re-association via GUI dialog.

## Tool set (ungated by choice)

`get_logins` (matches the entry's URL field only — the protocol has no
search-by-title/list-all), `get_totp`, `set_login` (url/login/password
required; optional `submitUrl`, `group`/`groupUuid`, `uuid`), `generate_password`,
`lock_database`, `get_database_groups`, `get_database_hash`, `associate`.

## Usage rules

- Standing login workflow for browser automation: on a login wall, call
  `get_logins` with the site's URL and fill the form; `get_totp` for 2FA.
  On signups: `generate_password` → register → `set_login` (into a matching
  `group` if one exists). Never echo password values into chat or tool output
  beyond what filling the form requires.
- Update quirk (KeePassXC 2.8.0 protocol): `set_login` **create** works, but
  **update-by-uuid silently fails** (resp `success:"true"` + `error:"error"`,
  count 0) even with "always allow updating" enabled. A successful create puts
  the literal string `"success"` in `error`, so real failures are
  `error=="error"`. To change a credential: create a new entry and delete the
  old one in the GUI (no protocol delete). Manual entries require a URL field —
  anything without one is invisible to `get_logins`.
- Non-web secrets (tokens, PINs, recovery codes, self-hosted services) are
  vaulted under pseudo-hosts (`wifi.local`, `github-pat.local`,
  `openai-recovery.local`, `mac-vnc.local`, …) so token lookups never collide
  with interactive-login URL matches.
- **Blind processing rule** for bulk plaintext secrets: write a script that
  parses the file locally so the model never reads plaintext; review only
  redacted structure (labels/URLs). If the model must see secrets, warn first
  that content transits the cloud provider (assume provider-side retention),
  prefer a local model, and rotate exposed crown-jewel credentials (email,
  banking, AWS, payment) after any exposure.
- Job-application fills use the **Bitwarden** MCP, not KeePassXC.
