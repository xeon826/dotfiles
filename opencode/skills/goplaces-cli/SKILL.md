---
name: goplaces-cli
description: >
  goplaces CLI for Google Places API (New) + Routes API. Load when running
  place searches, autocomplete, place details/reviews, photos, or directions/
  routes via goplaces, or managing the goplaces API key / key restrictions.
---

# goplaces — Google Places CLI

## Basics

- Binary: `~/.local/bin/goplaces` (release tarball from `openclaw/goplaces`;
  brew-only docs, same install pattern as gog).
- Queries Google Places API (New) + Routes API.

## Commands

- `autocomplete`
- `nearby`
- `search` (`--open-now/--min-rating/--lat/--lng/--type`)
- `resolve`
- `details --reviews`
- `photo`
- `route` — places along a route
- `directions` (`--mode walk|drive|bicycle|transit`, `--compare`, `--steps`,
  `--avoid-tolls/highways/ferries`, `--departure-time`)
- `--json` for scripting

## API key

- Key `goplaces-key` in shared personal project `<personal-gcp-project>`.
- Enabled APIs: Places API (New) + Routes API.
- Key is **API-restricted to those two** — API keys are bearer credentials with
  no consent flow, so the restriction is the blast-radius cap.
- Console restriction dialogs need the JS-click workaround (see gog skill), but
  both API enablement and key restriction changes work via `gcloud` CLI:
  account `<primary-gmail>` is authed; project id from
  `jq -r .installed.project_id ~/.config/gog/client_secret.json`;
  `gcloud services api-keys update <key-id> --api-target=service=…` — the flag
  requires the `service=` dict syntax, a bare service name fails.

## Environment

`GOOGLE_PLACES_API_KEY` must be set in BOTH `~/.zsh_api_keys` (interactive) and
`~/.openclaw/gateway.systemd.env` (unit) — same dual-env pattern as gog.

## Billing

Both APIs are metered — free monthly tier, billed beyond it; usage visible in
console Billing.
