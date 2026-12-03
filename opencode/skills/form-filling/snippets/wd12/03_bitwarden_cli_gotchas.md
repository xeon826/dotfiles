# Bitwarden CLI (`bw`) gotchas for Workday policy passwords (this cycle)

## Password generation

`generate({length})` can return alphanumeric-only. Workday policy requires a
special char — **compose passwords with guaranteed character classes** (upper +
lower + digit + symbol) instead of trusting generate alone.

## MCP tool quirks

- `create_item` wants `type: 1` (**numeric**, not the string `'login'`).
- **Validation errors ECHO ARGS** — never pass fresh secrets into a
  schema-uncertain call (the failed call's error output can leak them).
- `edit_item` param is `id` (not `item_id`).
- `list` requires `type: 'items'`.
