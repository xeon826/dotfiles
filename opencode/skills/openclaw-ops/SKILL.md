---
name: openclaw-ops
description: >
  Operating and troubleshooting OpenClaw (personal AI agent gateway): gateway
  systemd unit + PATH trap, Z.AI GLM provider, tailscale serve, phone pairing
  (QR + manual setup-code), acpx phone→OpenCode bridge with the V1/V2 spawn
  trap, embedding provider choice, onboarding crash recovery, memory offline
  rules, and the openclaw-opencode sessions plugin. Load when working on
  OpenClaw config, gateway lifecycle, phone pairing, ACP sessions, or embeddings.
---

# OpenClaw ops

## Gateway

- OpenClaw 2026.11.6, npm-global (`~/.npm-global/bin/openclaw`). Gateway: local mode, token auth, loopback:18789, run as `openclaw-gateway.service` systemd **user** unit. Canonical unit at `~/dotfiles/systemd/openclaw-gateway.service` (dotbot-linked); `openclaw gateway install` REGENERATES the unit — re-diff it after upgrades.
- Unit PATH is prepended with `/home/dan/.opencode/bin` in the canonical unit; a regenerated unit loses it — re-add. Stale `/usr/bin/opencode` 1.4.3 exists (not pacman-owned); harmless only while PATH prefers `~/.opencode/bin` first.
- Model: Z.AI GLM coding plan via `@openclaw/zai-provider` plugin ("Coding-Plan-Global" auth) — default `zai/glm-5.3`, endpoint `https://api.z.ai/api/coding/paas/v4`. Raw key lives in the state DB (`~/.openclaw/state/openclaw.sqlite`, `authProfiles.store`); config holds only a `zai:setup-<uuid>` profile ref.
- Tailscale: `gateway.tailscale.mode=serve` → gateway reachable at `https://<tailscale-serve-host>/` (loopback still bound; no GCP firewall). `tailscale set --operator=dan` is required or gateway serve fails on `sudo -n`. Tailnet HTTPS Certificates enabled in admin console (console.tailscale.com → DNS).

## Config & secrets

- Config `~/.openclaw/openclaw.json` is machine-owned (tmp-file+rename writes; a dotfiles symlink would be silently replaced — do not link it).
- SecretRefs `$OPENCLAW_GATEWAY_TOKEN` / `$DASHSCOPE_EMBEDDING_KEY` resolve from `~/.openclaw/gateway.systemd.env` (chmod 600, not in repo) for the unit and from `~/.zsh_api_keys` for interactive CLIs.
- Config `set` with a `$VAR` value resolves the SecretRef at write time — both the gateway process and the invoking shell need the env var present.
- Agent workspace `~/.openclaw/workspace` is OpenClaw's own git repo — keep it out of dotfiles.

## Phone pairing (S25)

- Device pairing: `openclaw qr` in a shell with `OPENCLAW_GATEWAY_TOKEN` sourced, scan with the app.
- If QR onboarding sticks at "Connecting Gateway / Opening Gateway connection" while `openclaw nodes list` shows paired+connected: force-stop the app, redo onboarding via **Set up manually → Enter setup code**, paste `openclaw qr --setup-code-only` output (base64 JSON blob with url+token; adb-drivable: tap the field, `input text`, tap "Use setup code").

## acpx bridge (phone → OpenCode)

- Plugin NOT bundled: `openclaw plugins install npm:@openclaw/acpx` + agent entry `agents.entries.opencode.runtime = {type:"acp", acp:{agent:"opencode", backend:"acpx", mode:"persistent", cwd:"/home/dan"}}`.
- Bind in app DM: `/acp spawn opencode --bind here` (replies stream from the ACP session; session id `agent:opencode:acp:<uuid>` in `openclaw sessions list`; `/acp close` unbinds, `/new` resets).
- **V1/V2 trap**: acpx's opencode alias defaults to `npx -y opencode-ai acp`; npm `opencode-ai` "latest" is the V1 line (1.19.6) which rejects V2 `permission` rules in `~/.config/opencode/opencode.jsonc` → spawn dies before handshake. Fix: plugin config override `plugins.entries.acpx.config.agents.opencode = {command:"/home/dan/.opencode/bin/opencode acp"}` — must be an OBJECT with `command` (string form fails schema); the registry resolves overrides first. `~/.acpx/config.json` overrides only the standalone acpx CLI, not the embedded backend.

## Embeddings

- Memory-search embeddings: `openai-compatible` provider → DashScope intl `text-embedding-v4`, dims 1024 (same stack as EverOS). The GLM coding plan is chat-only: zai embeddings return "Unknown Model" 1211; DeepSeek has no embeddings API.
- Env var is named `DASHSCOPE_EMBEDDING_KEY` — never `DASHSCOPE_API_KEY`: the bundled qwen-provider activates on seeing `QWEN_API_KEY`/`MODELSTUDIO_API_KEY`/`DASHSCOPE_API_KEY`, and an embedding-only key makes it refresh-fail → permanent "Some models could not be refreshed (qwen)" banner in the Android app. `plugins.entries.acpx.config.nativeAgents.qwen = false` suppresses the unauthenticated `acp-qwen` provider from acpx's registry.

## Caveats

- Onboarding crash trap: if activation fails, its rollback write is blocked by the config size-drop guard and the error blames the wrong thing; config is usually intact (audit trail in `diagnostic_events` table + `~/.openclaw/openclaw.json.rejected.*`) — finish the missing steps (`gateway.mode`, `gateway.auth`) manually instead of re-running onboard.
- `openclaw memory index/status` are offline-only — the gateway holds exclusive store ownership; stop the unit first (`memory search` works while it runs).
- `openclaw capability embedding create` uses provider-level config (`models.providers.*`), separate from the `memory.search.remote.*` keys.

## opencode sessions plugin

- `~/git_clones/openclaw-opencode` (id `opencode`): OpenClaw session catalog "opencode" + `/oc` command; loaded via `plugins.load.paths` + `plugins.entries.opencode.enabled:true` in machine-owned config.
- Resume = catalog adoption (gateway session with `acpSessionBinding{acpAgentId:"opencode", agentSessionId}`) + next-turn acpx `ensureSession({resumeSessionId})` → `opencode acp session/load` — no acpx patch.
- Gotchas: OpenCode `search` matches titles not ids; `{"data":…}` unwrap; lazy-runtime broken for load.paths plugins. Full contract: `~/.operator/guides/openclaw-opencode-plugin.md`.
- Edits: `openclaw plugins reload opencode`; typecheck `npx -p typescript tsc --noEmit` in the repo.
