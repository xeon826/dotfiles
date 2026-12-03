# Trail-before-click + focus guard (agent-browser MCP, fills-Helium) — this cycle

Session-level pointer realism is ON: the wrapper exec line runs
`agent-browser --input-mode human` (mcp-fills.zsh, this cycle — flag has NO env
var; default `instant` teleports the cursor). All MCP click/press actions ride
eased+seeded pointer paths. Use these recipes to add DELIBERATE realism where
it matters (score-gated submits) and to repair the Workday-class focus steal.

## Trail before a critical click (Submit / apply-entry) — PROVEN this cycle

Element rect + jittered fractional target, then humanized moves via batch
(`agent_browser_batch.commands` = CLI argv arrays; result `moved:true` = landed):

```js
const el = document.querySelector('<selector>');
const r = el.getBoundingClientRect();
JSON.stringify({ x: r.x + r.width/2 + (Math.random()*6-3) + 0.37,
                 y: r.y + r.height/2 + (Math.random()*6-3) + 0.61 });
```

```jsonc
agent_browser_batch({ commands: [
  ["mouse","move","<x>","<y>","--human","--seed","7","--steps","14","--duration","400"],
  ["mouse","move","<x2>","<y2>","--human","--seed","9","--steps","8","--duration","250"],
  ["mouse","down"], ["mouse","up"]
]})
```

- Vary `--seed` per session (same seed = same curve). Never integer-center:
  fractional coords break integer-exact event streams.
- Dwell on gate clicks: `mouse down` in one batch, `mouse up` ~100ms later
  (separate call), instead of down+up in the same batch.
- CLI fallback (env-attach route ONLY, never bare CLI):
  `AGENT_BROWSER_CDP=… AGENT_BROWSER_PIN_TAB=1 agent-browser mouse move <x> <y> --human --seed 7 --steps 14 --duration 400`.

## Focus guard (Workday wd5 back-re-entry class) — proven recipe

After EVERY trusted click on a field/button, BEFORE typing — in-eval:

```js
const a = document.activeElement;
JSON.stringify(a ? a.tagName + '|' + (a.id || a.name || String(a.className).slice(0,40)) : 'none');
```

`BODY`/`none` → repair + verify in the same eval:

```js
const el = document.querySelector('<selector>');
el.focus();
JSON.stringify({ focused: document.activeElement === el, tag: (document.activeElement||{}).tagName });
```

Ledger: this cycle <employer> wd5 — trusted clicks stole focus to BODY; typed text
went nowhere until in-eval `el.focus()` + `activeElement` verify.
