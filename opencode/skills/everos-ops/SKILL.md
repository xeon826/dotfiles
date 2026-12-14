---
name: everos-ops
description: >
  Operating and troubleshooting the EverOS memory server (ever-opencode OpenCode
  plugin + everos.service systemd user unit): npm plugin install/store mechanics,
  releases via npm stage publish, server.env secrets, qwen-flash/DashScope LLM
  provider, cost-cut config, circuit breaker, the everalgo JSON-repair patch,
  and ops/recovery commands. Load when working on EverOS memory, flush/search
  failures, plugin publishing, provider/cost changes, or unit lifecycle.
---

# EverOS memory server ops

## Plugin install mechanics

- `ever-opencode` plugin (repo `~/git_clones/ever-opencode`) is installed globally: the `plugins` array entry is the bare name `ever-opencode`; OpenCode resolves `@latest` from npm into its own store (`~/.cache/opencode/npm/ever-opencode@latest/<ts>/node_modules/…`). The loader ignores `~/.config/opencode/node_modules` — npm-installing there does nothing.
- OpenCode ≥2.2.5's bundled npm refuses git-dependency fetches (`allow-git` ignored → EALLOWGIT), so `github:` specifiers don't work; `dist/` is committed on tags so git installs won't need scripts (bun blocks git-dep lifecycle scripts anyway).
- Releases: npm token is bypass-2FA granular → **stage-only**. `npm stage publish`, then approve with the security key under npmjs.com → Settings → Staged Packages. Restart OpenCode sessions/service after publishing — the running server caches the plugin registry (`opencode run --standalone` bypasses for testing).
- Plugin config entry carries `everosUrl` + `flushEvery: 10` (raised from default 3 to cut cost). Dev sandbox: `~/git_clones/everos-sandbox/` project-local config with `logLevel: debug` + `flushEvery: 2`; rebuild `dist/` + restart that session after edits; captures land in the `everos-sandbox` scope.
- Tests in the clone: `npm test` (hermetic), `npm run test:integration` (live round-trip).

## Server deployment

- Runs as `everos.service` systemd **user** unit: enabled + linger. Canonical unit at `~/dotfiles/systemd/everos.service`, symlinked into `~/.config/systemd/user/`.
- Secrets: `~/.config/everos/server.env` (chmod 600, not in repo); sanitized template `~/dotfiles/everos/server.env.example`.
- LLM extraction + retrieval decider: DashScope intl **qwen-flash** (DeepSeek was ~$135/mo; qwen-flash ~$0–3/mo at cut volume — this cost delta is why qwen-flash is the provider; the `deepseek-chat` key in `~/.zsh_api_keys` is now unused everywhere). Uses the same DashScope key as embeddings (`text-embedding-v4`, dims 1024) — one `server.env` slot value, so a key rotation means updating both. Do NOT use the GLM coding endpoint: its plan-wide rate limit (`429 code 1302`) is exhausted by the plugin's per-turn traffic.
- Rerank unconfigured (DeepInfra needs a signup; DashScope intl lacks `gte-rerank-v2`) — search runs RRF-only.
- Configs `~/.everos/{everos,ome}.toml` symlinked to `~/dotfiles/everos/`. Memory store: `~/.everos/opencode/<project>/users/dan/` — plain markdown episodes.

## Cost-cut config (active)

- `ome.toml`: disables `extract_agent_case` + `trigger_skill_clustering` + `extract_agent_skill` (agent pipeline = one LLM call per agent memcell, the dominant spend).
- `everos.toml`: `[decider] max_rounds` 1 (reduced from 3). Combined ~90% cost reduction.

## Circuit breaker (ever-opencode 0.2.2)

- Global failure-streak breaker (`src/breaker.ts`, `withCircuitBreaker` client wrapper chokepointing recall/capture/compaction/tools): 3 consecutive memory-call failures open the circuit; skips are silent (debug log, no network I/O, never break a turn); backoff 10m→20m→40m capped 1h; one warning per opening; success resets. Additive to the per-session unreachable latch — `CircuitOpenError` never trips it.
- After publishing/approving a new version, the OpenCode npm store cache may still hold the old one — restart OpenCode sessions/service to load it.

## Local everalgo patch

- `~/dotfiles/everos/everalgo-json-repair.patch` (everos 1.5.1): adds `_loads_lenient` trailing-comma repair to everalgo's four extractors (episode/profile/atomic_fact/foresight); strict `json.loads` fails intermittently on lax JSON and 500s `/flush`. Upstream: EverMind-AI/EverOS issue #564; draft at `~/dotfiles/everos/issue-draft.md`.
- Reapply after `uv tool upgrade everos`:
  `patch -p1 -d ~/.local/share/uv/tools/everos/lib/python3.12/site-packages < ~/dotfiles/everos/everalgo-json-repair.patch`

## Ops commands

- Logs: `journalctl --user -u everos`; restart: `systemctl --user restart everos`; full memory reset: `rm -rf ~/.everos/opencode && systemctl --user restart everos`.
- `everos cascade rebuild`: stop the unit first; it does **not** read server.env (systemd-only) — export `EVEROS_EMBEDDING__API_KEY` inline or it re-indexes keyword-only.
- Never run manual `everos server start` while the unit is active — it holds the index lock.
- Sessions degraded by a server outage stay degraded until reopened; new sessions re-arm automatically.

## Provider rollback

- Pre-switch backup `~/.config/everos/server.env.bak-20261201`; rollback = copy it back + restart unit. Plan doc: `~/.opencode/plan/qwen-flash-switch.md`.
