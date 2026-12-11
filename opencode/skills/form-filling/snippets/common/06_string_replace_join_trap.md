# common/06 — Code Mode string-replace `join(function)` trap (<employer> 696, this cycle)

## The trap

Filling the ten `[category]` resume placeholders via Code Mode used:

```js
item.content = item.content.split(from).join(() => { n1++; return to; });
```

**`Array.prototype.join` does NOT invoke function replacements** (unlike `String.replace`).
A function arg is coerced with `toString()` and used as the SEPARATOR text, and the
callback never executes, so:

1. The count `n1` stays 0 even on hits → a false "MISS" report.
2. On hits, the literal function SOURCE (`"() => { n1++; return to; }"`) is spliced in as
   the replacement — silent corruption.
3. The post-mutation bracket-leak scan can read CLEAN because the injected function source
   happens to contain no `[` — the corruption hides from the gate that would catch it.

## Working pattern (count first, plain string join)

```js
const cnt = (s, t) => s.split(t).length - 1;
const n1 = cnt(item.content, from);
if (n1 > 0) item.content = item.content.split(from).join(to); // plain string
```

Verify with a per-token hit report (content + structured.description counts) BEFORE the
leak scan, and abort the write if any token missed. Server untouched when this fired — the
gate-abort pattern (build → verify → write only if clean) contained the bug to one wasted
call.

## Related

- Resume placeholder fills are per-ROW keyed (same `[programming language]` token appears
  in multiple employer rows with different fills) — match rows by a distinctive substring
  (company name / "Sabbatical"), never global replace.
