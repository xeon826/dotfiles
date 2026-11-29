# Smartapply staged-resume identity check (browser-harness; <employer> this cycle)
# PROVEN: window._initialData carries savedFile.contentHash = sha256 of the UPLOADED
# file bytes. Compare against sha256sum of the local PDF — prefix match = byte-level
# identity proof. This catches the SAME-FILENAME wrong-resume near-miss (a previous
# application's copy staged under the identical Resume-<LastName>.pdf name).
import json
res = js("""(() => {
  const s = JSON.stringify(window._initialData || {});
  const sf = s.match(/"savedFile":\\{[^}]*\\}/);
  const times = [...s.matchAll(/"uploadedAt":"(\\d+)"/g)].map(m => m[1]);
  const hashes = [...s.matchAll(/"contentHash":"([a-f0-9]{16})/g)].map(m => m[1]);
  return JSON.stringify({savedFile: sf ? sf[0].slice(0, 350) : null, times, hashes});
})()""")
print(res)   # hashes[x] prefix must match `sha256sum local.pdf`

# Note: _initialData is a snapshot from the LAST FULL PAGE LOAD — SPA routing does
# not refresh it. Reload the review/preflight URL first (accept the beforeunload
# dialog; the draft persists server-side) or the hash you read may be stale.

# Visual proof without trusting filenames: resumeThumbnailData is a base64 PDF
# render of exactly what Indeed parsed. browser_exec Python runs on the host, so
# ship the b64 straight to disk and pdftotext it:
b64 = js("""(() => {
  const s = JSON.stringify(window._initialData || {});
  const m = s.match(/"resumeThumbnailData":"([^"]+)"/);
  return m ? m[1] : 'NO THUMB';
})""")
if b64 and b64 != 'NO THUMB':
    open('/tmp/opencode/indeed_thumb_b64.txt', 'w').write(b64.strip())
# then: base64 -d /tmp/opencode/indeed_thumb_b64.txt > render.pdf && pdftotext render.pdf - | head -40
# (Indeed's render pipeline = headless Chrome/Skia; title line + summary + skills order visible)
