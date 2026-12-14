---
name: phone-bridge
description: >
  Phone MCP / ADB wireless access to the Galaxy S25. Load when connecting to,
  pairing, re-pairing, or troubleshooting the phone via `adb` or the `phone`
  MCP (uvx phone-mcp) — "failed to connect", "more than one device/emulator",
  wireless debugging port rotation, mDNS discovery.
---

# Phone MCP — ADB wireless (Galaxy S25)

## Stack

- `phone` MCP = `uvx phone-mcp`, shells out to `/usr/bin/adb` (android-tools 37).
- `adb mdns services` finds the S25's `_adb-tls-connect._tcp` service
  automatically (currently `<phone-mdns-ip>:<port>`).

## Pairing model

Discovery ≠ authorization. One UI regenerates adbd's TLS identity and rotates
the port whenever Wireless debugging is toggled off/on (and on some reboots/OS
updates), dropping the old pairing.

- Failure signature: "failed to connect" with the port reachable (`nc -zv` OK).
- The client key `~/.android/adbkey` is never the cause; revocation is always
  phone-side. A stale `~/.android/adb_known_hosts.pb` fingerprint cache is also
  not the cause — deleting it does not help once the client key is revoked.

## Re-pair flow

1. Phone → Settings → Developer options → Wireless debugging →
   "Pair device with pairing code".
2. `adb pair <ip>:<port> <code>`
3. `adb connect <ip>:<port>`

## Dual-transport gotcha

After pairing the device often appears TWICE: the explicit `<ip>:<port>`
transport plus an `adb-<serial>…._adb-tls-connect._tcp` mDNS transport. phone-mcp
then dies with "adb: more than one device/emulator". Fix:

```
adb disconnect adb-<serial>…._adb-tls-connect._tcp
```

Keep only the IP transport.

## USB fallback

USB debugging auth is the sticky alternative when wireless pairing churn gets
annoying.
