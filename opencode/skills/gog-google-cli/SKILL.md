---
name: gog-google-cli
description: >
  gog CLI/MCP for Google Workspace (Gmail, Calendar, Drive, Contacts, Docs,
  Sheets). Load when driving gog, doing gog auth (remote split flow, keyring,
  refresh-token expiry), hitting Google consent-screen/Testing-mode issues,
  or converting markdown to Google Docs.
---

# gog — Google Workspace CLI

## Basics

- Binary: `~/.local/bin/gog` (GitHub release tarball from `openclaw/gogcli`;
  gogcli.sh documents only brew/docker/source-build, no `go install`; Arch has
  no brew).
- Services: gmail, calendar, drive, contacts, docs, sheets — the store token
  must cover all six; re-grant if it silently drops to a subset.
- MCP: `gog` entry in opencode.jsonc runs `gog --account <primary-gmail> mcp`
  via a zsh wrapper sourcing `~/.zsh_api_keys` + `GOG_KEYRING_BACKEND=file`.
  Default read-only policy — 11 read tools (calendar_events,
  drive_search/drive_get, docs_get, sheets_read_range, gmail
  search/get/thread/drafts/labels). Write tools stay hidden without
  `--allow-write` (enable via config.json `mcp` block or CLI flags).
- Email routing: "my emails" goes through the Thunderbird MCP, not gog.

## Auth setup

- OAuth client `gog-cli-desktop` in GCP project `<personal-gcp-project>`;
  secret at `~/.config/gog/client_secret.json` — **dir 700 + file 600**
  (dir 600 kills the traverse bit; `gog auth credentials set` fails with
  "permission denied").
- Consent screen: External/**Testing**, `<primary-gmail>` sole test user.
  Consequence: refresh tokens expire after ~7 days → re-auth recurs.
- Keyring: **file backend**. `GOG_KEYRING_BACKEND=file` + `GOG_KEYRING_PASSWORD`
  must be set in BOTH `~/.zsh_api_keys` (interactive) and
  `~/.openclaw/gateway.systemd.env` (unit). Password must exist BEFORE
  `gog auth credentials set` (auto keyring tries D-Bus first, times out 10 s
  headless, then prompts without a TTY).
- Grant: `gog auth credentials set <file>` then
  `gog auth add <primary-gmail> --services gmail,calendar,drive,contacts,docs,sheets`.

## Remote split auth flow (local listener flow is flaky here — use this)

1. `gog auth add --remote --step 1` → prints `auth_url`, exits.
2. Complete consent in the fills Helium instance (`AGENT_BROWSER_CDP` =
   webSocketDebuggerUrl from `curl 127.0.0.1:9223/json/version`,
   `AGENT_BROWSER_PIN_TAB=1`): account chooser → unverified-app Continue →
   scope Select all → Continue.
3. Recover the full callback URL (with `code=`) from `curl 127.0.0.1:9223/json`
   (address bar shows only chrome-error) or devtools Network tab
   (`ERR_CONNECTION_REFUSED` GET). The failed `127.0.0.1:<port>` page load after
   Allow is expected.
4. `gog auth add --remote --step 2 --auth-url "<redirect URL>"`.

A consent code is PKCE-bound to its run: killing `gog auth add` before the
callback lands orphans it — re-run step 1 rather than reusing an old URL.

## Google-side gotchas (Testing mode)

- Testing mode hard-blocks non-test-users ("Access blocked: … not completed the
  Google verification process"); with test user + propagation it downgrades to
  "Google hasn't verified this app" with a Continue bypass.
- Audience→Test users dialog silently drops the entry unless committed as a
  chip (type + Enter, confirm chip row AND counter >0/100 before Save, reload
  and verify the grid row — Save can still drop it).
- Test-user/branding propagation takes minutes.
- New-console Auth Platform wizard has synthetic-click-resistant widgets: use
  native JS clicks (`.click()` on `input.mdc-checkbox__native-control` / the
  button); a failed final Create just re-renders with no error.
- Enable the six APIs before authorizing: gmail, calendar-json, drive, people,
  sheets, docs.

## Usage quirks

- Diagnostics: `gog auth list --check` + `gog auth doctor`.
- gmail commands need a query arg (`gog gmail list "<query>"`).
- `gog gmail get --format raw` emits a 3-line TSV preamble
  (id/thread_id/label_ids) — strip before `email` parsing.
- Marketing-list unsubscribe: RFC 8058 one-click =
  `curl -X POST '<List-Unsubscribe https url>' -d 'List-Unsubscribe=One-Click'`
  (browser only when Cloudflare blocks curl or the header is missing).
- Docs markdown conversion: `docs create --file` / `docs write --markdown` do
  NOT convert markdown bullets or hard line breaks. Working route for a
  formatted Doc: HTML → .docx via LibreOffice (`office_convert_document`) →
  `gog drive upload <docx> --convert-to doc`.
- gog `cat`/`structure` flatten in-paragraph line breaks (Docs stores `\v`) —
  check `docs raw` JSON before assuming a doc is broken.
