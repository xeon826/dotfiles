---
name: image-generation
description: Generate or edit images with Z.AI image models (GLM-Image / CogView-4) via the standard pay-as-you-go API. Use when the user asks to create, generate, draw, render, or edit an image, picture, logo, icon, illustration, diagram mockup, or artwork.
---

# Image generation (Z.AI)

Z.AI image models (GLM-Image, CogView-4) run on the STANDARD pay-as-you-go API (`api.z.ai/api/paas/v4`), billed against the z.ai account balance. The GLM coding plan can NEVER generate images — its endpoint is a 3-model chat whitelist.

Config wiring (opencode.jsonc): `provider.zai.models.{glm-image,cogview-4}` with `type: "image"`, plus `experimental.image_generate.model`. Key: auth.json `zai` entry / `ZAI_API_KEY` in `~/.zsh_api_keys`. Registry quirk: `opencode models` may not list the image models even though `generate_image` resolves them.

## Method — direct REST call

Do NOT use OpenCode's built-in `generate_image` tool for zai: its openai-compatible image client fails with `zai/zai-images does not support n` (harness bug, 2026-12-01). Call the REST endpoint directly (proven working — auth passes; only an empty balance blocks it):

```bash
set -a; source ~/.zsh_api_keys >/dev/null 2>&1; set +a
mkdir -p /tmp/opencode
resp=$(curl -s -X POST https://api.z.ai/api/paas/v4/images/generations \
  -H "Authorization: Bearer $ZAI_API_KEY" -H "Content-Type: application/json" \
  -d '{"model":"glm-image","prompt":"<PROMPT>","size":"1024x1024"}')
echo "$resp" | jq -c '.'   # inspect first: errors come back as {"error":{...}}
url=$(echo "$resp" | jq -r '.data[0].url // empty')
[ -n "$url" ] && curl -s "$url" -o "/tmp/opencode/image-$(date +%s).png" && echo "saved"
```

- Model: `glm-image` (default, ≈$0.015/image). Fallback `cogview-4` (≈$0.01/image) only if glm-image returns a model-not-found error — never switch models for billing errors. Output carries a watermark.
- The response is `{"created":…,"data":[{"url":"…"}]}` — download the URL promptly (links expire).
- One image per call; several images = several calls. Never repeat a request unless the user asks.
- Edits/reference images: pass base64 data URLs in an `image` (or `images`) array field — check the z.ai docs shape before assuming; single-image edit first.

## Errors

- HTTP 429 `{"error":{"code":"1113","message":"Insufficient balance..."}}` — z.ai balance is empty. Report the top-up need (z.ai console → billing); do NOT retry or switch models: billing is per-platform, not per-key.
- Auth/401 — the `ZAI_API_KEY` in `~/.zsh_api_keys` is stale; tell the user. Never echo key values.
- Never fall back to coding-plan models/endpoints — they cannot serve image models by design.

## Prompting

Be specific: subject, style, composition, lighting/mood, and the EXACT text that must appear in the image. Image models render text literally — misspelled prompt text becomes misspelled image text; keep in-image text short. Default `size` 1024x1024 unless the user asks otherwise.

Only generate when the user explicitly asks for an image; if one would merely help, offer it first.
