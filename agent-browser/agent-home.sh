#!/usr/bin/env bash
# agent-home.sh — open a dedicated Helium "agent home" window on special:form-fill.
#
# The tabgroup-ext extension ADOPTS this window (it carries a sentinel tab whose
# URL contains #agent-home) instead of creating a new window mid-fill, so no
# Helium window ever maps during a fill — meaning no focus steal, ever. The
# script is idempotent: re-running is a no-op while the home window lives.
#
# Requires Helium running with the wrapper's debugging port (9222).
set -euo pipefail

VERSION_URL="http://127.0.0.1:9222/json/version"
curl -sf --max-time 2 "$VERSION_URL" >/dev/null || {
  echo "Helium CDP not live — start Helium via ~/.local/bin/helium first" >&2
  exit 1
}
WSURL=$(curl -sf "$VERSION_URL" | grep -o '"webSocketDebuggerUrl": *"[^"]*"' | sed 's/.*"\(ws[^"]*\)"/\1/')

python3 - "$WSURL" <<'PYEOF'
import asyncio, json, subprocess, sys
import websockets

SENTINEL = "about:blank#agent-home"

def hypr_json(*args):
    out = subprocess.run(["hyprctl", *args], capture_output=True, text=True).stdout
    try:
        return json.loads(out)
    except Exception:
        return []

async def main():
    ws_url = sys.argv[1]
    focus_before = None
    aw = subprocess.run(["hyprctl", "activewindow", "-j"], capture_output=True, text=True).stdout
    try:
        focus_before = json.loads(aw).get("address")
    except Exception:
        pass
    helium_before = {c["address"] for c in hypr_json("clients", "-j") if c["class"] == "helium"}

    async with websockets.connect(ws_url, max_size=50 * 1024 * 1024) as ws:
        mid = 0
        async def send(method, params=None):
            nonlocal mid; mid += 1
            await ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
            return mid
        async def recv_until(rid, timeout=10):
            while True:
                d = json.loads(await asyncio.wait_for(ws.recv(), timeout))
                if d.get("id") == rid:
                    return d

        rid = await send("Target.getTargets")
        infos = (await recv_until(rid))["result"]["targetInfos"]
        if any(t["type"] == "page" and "#agent-home" in t["url"] for t in infos):
            print("agent home window already exists — nothing to do")
            return

        rid = await send("Target.createTarget", {"url": SENTINEL, "newWindow": True})
        await recv_until(rid)
        await asyncio.sleep(1.2)

        helium_after = [c["address"] for c in hypr_json("clients", "-j") if c["class"] == "helium"]
        new = [a for a in helium_after if a not in helium_before]
        if not new:
            print("WARNING: home window opened but no new Hyprland client matched — move it manually", file=sys.stderr)
            return
        addr = new[0]
        subprocess.run(["hyprctl", "dispatch",
                        f'hl.dsp.window.move({{window = "address:{addr}", workspace = "special:form-fill", follow = false}})'],
                       capture_output=True)
        if focus_before:
            subprocess.run(["hyprctl", "dispatch", f'hl.dsp.focus({{window = "address:{focus_before}"}})'],
                           capture_output=True)
        print(f"agent home window {addr} -> special:form-fill")

asyncio.run(main())
PYEOF
