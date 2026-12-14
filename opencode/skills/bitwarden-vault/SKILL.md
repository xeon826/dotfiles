---
name: bitwarden-vault
description: >
  Bitwarden vault via the bitwarden MCP (official mcp-server wrapping the bw
  CLI). Load when retrieving/storing job-fill credentials, unlocking the
  session, or hitting free-tier limits (TOTP, attachments, file Sends).
---

# Bitwarden — bitwarden MCP

## Install & wiring

- Server: official bitwarden/mcp-server (npm `@bitwarden/mcp-server`, bin
  `mcp-server-bitwarden`) wrapping the Bitwarden CLI `bw` (`@bitwarden/cli`).
- Both are npm-global in `~/.npm-global` **because the Arch `bitwarden-cli`
  package pins `nodejs-lts-jod` and conflicts with the system `nodejs-26`** —
  never switch to pacman unless the node situation changes, and migrate both
  packages together.
- opencode.jsonc uses a zsh wrapper sourcing `~/.zsh_api_keys` for
  `BW_SESSION`.

## Session unlock

- The `BW_SESSION` token expires after inactivity — refresh with
  `bw unlock --raw`, or the in-session `unlock` tool pops a zenity/kdialog
  password dialog (master password never crosses MCP; headless sessions must
  use the manual `bw unlock --raw` flow).
- Setup: `bw login` + `bw unlock --raw` → add `export BW_SESSION=…` to
  `~/.zsh_api_keys`. Never commit the token.

## Free-tier limits

- Works on free: vault ops — items, folders, generate, text Sends, device
  approval.
- Dead on free (Premium, $19.80/yr): TOTP-in-vault, file attachments, file
  Sends → `get_totp`/`create_attachment`/`create_file_send` unavailable;
  **TOTP retrieval goes through KeePassXC's `get_totp`** (or the code is
  supplied interactively).
- Org-admin tools need `BW_CLIENT_ID`/`BW_CLIENT_SECRET` from a Teams/Enterprise
  org — unset here.
- `BW_ALLOWED_DIRECTORIES` is unset: file tools are rejected by design.

## Role split

Job-application fill credentials come from Bitwarden; KeePassXC covers TOTP and
general browser-automation logins.
