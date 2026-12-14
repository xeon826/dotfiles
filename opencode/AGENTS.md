# OpenCode global instructions

## Convention

- This file is loaded into EVERY session (it doubles as `~/.config/opencode/AGENTS.md` via the
  dir symlink). Keep it to cross-cutting rules + the routing table only — do not grow it with
  tool runbooks. Target ≤100 lines.
- Per-tool operational runbooks live as on-demand skills: `skills/<name>/SKILL.md`, loaded when
  the description matches the task. Per-directory config notes live in the AGENTS.md next to
  that tool's directory (lazy-loaded when that subtree is touched): `hypr-custom/`,
  `nvim/`, `agent/`, `quickshell/ii/`.
- MCP servers inject their own usage instructions per session — do not duplicate MCP usage docs
  in notes or skills; record only machine facts (wiring, paths, gotchas the server doesn't say).
- When adding a new tool: put its runbook in a skill, add one routing line here. Nothing else.

## Repo hygiene — this repo is PUBLIC

`github.com/xeon826/dotfiles` is **public**; history was rewritten 2026-12-04 and again
2026-12-11 to strip personal data (git-filter-repo, force-pushed). Never commit identity
literals (legal name, phone, email, street address/city, DOB, LinkedIn URL, personal
domain, LAN IPs / MACs / device IDs, project ids, ssh user@host targets) or application
metadata (employer names, session dates, tracker row numbers, outcomes) to any tracked
file. Applicant identity data lives ONLY in the gmaj application context; the Gmail
account is `$PRIMARY_EMAIL` from `~/.zsh_api_keys`. Placeholders like `<primary-gmail>` /
`<tailscale-serve-host>` / `<employer>` resolve from env/keyring on the machine, not
literals.

## DRY — "Every piece of knowledge must have a single, unambiguous, authoritative representation within a system" (Hunt & Thomas, The Pragmatic Programmer)

Apply DRY broadly — not just code (dedupe via functions/abstractions) but database schemas, test
plans, build systems, and documentation too. Prefer abstractions that are unlikely to change, or
normalize data so redundancy never exists. Done right, changing one element never requires
touching logically unrelated elements, and related elements change predictably and stay in sync.
When you find yourself copy-pasting knowledge across files, extract it to its single
authoritative source instead.

Try to refrain from using insider lingo when talking about finances.

## Git

Never `git commit` or `git push` on your own initiative — in any repo, including when a
project's workflow (CI-on-merge, PR flow) makes it convenient. Prepare the changes, leave the
branch/working tree ready, and tell the user it's ready; only commit or push when they
explicitly ask in that request. Project conventions about commit style apply only once the user
has asked for the commit.

When a project's rules change, update its AGENTS.md — extend existing sections where possible,
prune what becomes stale, and don't append narration of routine code changes (commit messages
cover that).

## Routing table

- Phone/ADB (Galaxy S25) → skill `phone-bridge`
- Browser automation (any surface) → skill `browser-automation-stack`; job-application fills →
  also skill `form-filling`; BrowserOS neo usage → skill `browseros-neo`
- EverOS memory server → skill `everos-ops`
- OpenClaw gateway/plugins → skill `openclaw-ops`
- Google Workspace CLI (gog) → skill `gog-google-cli`. "My emails" → Thunderbird MCP, not gog;
  non-Google accounts are Thunderbird-only
- Google Places CLI → skill `goplaces-cli`
- Google Ads MCP → skill `google-ads-mcp`
- KeePassXC → skill `keepassxc-vault`; Bitwarden → skill `bitwarden-vault` (job-fill creds =
  Bitwarden; TOTP = KeePassXC)
- LibreOffice MCP → skill `libreoffice-mcp`
- "My resume" → skill `gmaj-resume` (master resume, omit `resume_id`)
- Reminders → Thunderbird MCP `createEvent` on `<gmail-calendar-id>` with popup alarms; local
  "Home" calendar is read-only
- Hyprland config → `hypr-custom/AGENTS.md`; hyprland-mcp server → skill `hyprland-mcp-ops`;
  nested Xephyr session → skill `nested-xephyr`
- VNC MCP → skill `vnc-mcp-ops`; pepeScraper → skill `pepescraper-mcp`
- Custom subagents (hidden, launch by exact name) → `agent/AGENTS.md`
- Image generation → skill `image-generation`
- OpenCode plugins (time-context, sudo, slim panes) → skill `opencode-plugins`
- FreeTube → skill `freetube-ops`; Vocalinux → skill `vocalinux-ops`
- pacman ii-repo → skill `pacman-ii-repo`; wl-freeze → skill `wl-freeze`
- Game save sync → `~/dotfiles/game-save-sync.md`
