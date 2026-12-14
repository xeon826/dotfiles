---
name: google-ads-mcp
description: >
  Google Ads MCP server facts and troubleshooting: mcp-google-ads (Rust) and
  google-ads-official servers, developer-token sunset, API version rules,
  credential split (ADC → credentials.json + token.json), MCC container
  account. Load when querying Google Ads via MCP, fixing auth/version errors,
  or rebuilding the server.
---

# Google Ads — MCP servers

## `google-ads` (primary)

- FGRibreau/mcp-google-ads (Rust). Rebuild after pulling in `~/git_clones/mcp-google-ads`: `cargo build --release`.
- Targets Google Ads account `<ads-cid>` (GiveMeAJob) with direct OAuth access — no `GOOGLE_ADS_LOGIN_CUSTOMER_ID` needed.
- **Developer-token sunset (2026-09-09)**: the API no longer validates the `developer-token` header — `GOOGLE_ADS_DEVELOPER_TOKEN` in `~/.zsh_api_keys` is an inert placeholder. API access level is tied to the `<marketing-gcp-project>` Google Cloud project (Test level; Explorer application pending).
- Auth: authorized-user ADC at `~/.config/google-ads/user-adc.json`, split into:
  - `~/.mcp-google-ads/credentials.json` (`installed` OAuth-client format)
  - `~/.mcp-google-ads/token.json` (refresh token)
  The server requires both.
- API versions ≤v22 are blocked; the server defaults to v25 (`GOOGLE_ADS_API_BASE_URL` overrides).
- Manager account `Dan API MCC` (<mcc-cid>) exists only as a container; its API Center form handles just the App Conversion Tracking API.

## `google-ads-official`

- Official `uvx google-ads-mcp`; uses the ADC directly (no credential split).

## Access rule

Querying production accounts additionally requires the account itself to allow access.
