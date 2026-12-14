# dotfiles (repo root)

Machine-level setup notes that are not tied to a specific tool's config
directory. Per-tool notes live in the AGENTS.md next to that tool's
directory (e.g. `opencode/AGENTS.md`, `hypr-custom/AGENTS.md`); operational
runbooks for tools without a config dir here live as OpenCode skills in
`opencode/skills/` (on-demand, trigger-matched). The routing table for all
of it is in `opencode/AGENTS.md`.

- `game-save-sync.md` — runbook for the game save sync mesh (desktop ↔ Steam Deck ↔ phone): syncthing folder, per-game symlinks, GSE Saves doctrine, add-a-game steps, deck/phone ops.
