# GH Download-button byte-proof (blob capture + direct digest)

**Surface:** agent-browser MCP on fills-Helium (async IIFE evals OK). Proven this cycle <employer> GH
classic form (<employer-board-domain>, req <posting-id>, <tracker-row> re-fill).

**Why:** the gd-smartapply byte-proof recipe (in-frame `fetch(a.href)` + crypto.subtle) does not
transfer to GH forms whose Download control is a plain BUTTON (no href/formaction, JS handler).
Patching `window.open` + fetching the captured `blob:` URL fails — GH revokes the blob URL right
after the anchor click ("Failed to fetch").

**Working recipe — capture the Blob OBJECT itself, digest it directly in the same eval:**

```js
(async () => {
  const blobs = [];
  const origCreate = URL.createObjectURL.bind(URL);
  URL.createObjectURL = function(obj) { if (obj instanceof Blob) blobs.push(obj); return origCreate(obj); };
  const dl = [...document.querySelectorAll('button')].filter(b => (b.textContent||'').trim() === 'Download');
  if (!dl.length) return JSON.stringify({err:'no Download'});
  dl[0].click();
  await new Promise(res => setTimeout(res, 4000));
  URL.createObjectURL = origCreate;
  if (!blobs.length) return JSON.stringify({err:'no blob captured'});
  const buf = await blobs[0].arrayBuffer();
  const d = await crypto.subtle.digest('SHA-256', buf);
  const hash = [...new Uint8Array(d)].map(b => b.toString(16).padStart(2,'0')).join('');
  return JSON.stringify({size: blobs[0].size, type: blobs[0].type, sha256: hash});
})()
```

Verify `sha256` == `sha256sum <staged pdf>` and `size` == local byte count. The captured `size`
alone (Blob.size in the first pass) is already a strong identity signal when combined with the
upload that just completed.

**Companion trap:** the DESKTOP download of the same file can silently not overwrite
(`~/Downloads/Canonical-Resume.pdf` kept the old bytes/mtime after a second Download click) —
never trust a re-hash of a stale download file; the in-page blob digest is the reliable path.

## GH board liveness probe shape (this cycle, <employer>)

`GET /v1/boards/<token>/jobs/search?q=<term>` returns `{"status":404,"error":"Job not found"}` when
ZERO results match (not the `{"meta":{"total":N}}` shape) — but verify the board token FIRST via
the root (`/v1/boards/<token>/jobs` returns the full list; a wrong token 404s there too).
Authoritative liveness check = full-list enumeration + title regex; a "search 404" alone is just
zero matches. <employer> board token = `<employer>` (root serves 107 jobs; req missing from the
enumeration + Indeed expiry banner = dead ×2).
