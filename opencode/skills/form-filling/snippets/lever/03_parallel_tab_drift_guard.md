# Lever — parallel-fill tab drift guard (2026-11-30, Safe Security fill)

With multiple agents sharing the fills-Helium daemon, `get_url` can report the
daemon's **active tab** rather than the bound target. Drift was observed between
tool calls within a single execute. Only in-eval `location.href` is authoritative.

## Doctrine

Every mutation needs a guarded re-bind + in-eval URL check that bails on foreign
URLs. agent-browser MCP pattern per fill/eval batch:

1. `tab list` → find the Lever tab, `tab tN` re-bind by index.
2. In the SAME call, eval `location.href` and BAIL (do not touch anything) unless
   it matches the expected Lever host/path.
3. Only then run fill/eval mutations.
4. After the batch, re-verify `location.href` in-eval (not via get_url) to confirm
   no mid-batch drift.

```
# Pseudocode per mutation batch (MCP tools):
tab list            # locate index of jobs.lever.co tab
tab t<N>            # re-bind
eval "location.href"  # must match /jobs.lever.co/... else ABORT
fill 'input[name="..."]' '...'
eval "location.href"  # re-confirm, no drift
```

Never trust `get_url` alone — it reads the daemon's active tab.
