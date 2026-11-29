# In-page file upload WITHOUT CDP — chunked base64 -> File -> DataTransfer.
# Proven this cycle Coinbase GH fill (resume + cover letter, byte-exact).
# Use when cdp() is broken (sessionId errors on all domains) and upload_file()
# is unavailable/failing. The change event fires React's onChange with real
# File objects; staging proof = filename chip renders + size matches local.
#
# REUSABLE CELL — paste into browser_exec. Chunk size MUST stay <=40KB:
# a ~208KB single js() payload crashes the harness transport
# ("Separator is not found, and chunk exceed the limit").

import base64, time

def js_repr(s):
    return "'" + s + "'"

def push_chunks(b64, chunk_size=40000):
    js("window.__chunks = []; return 'reset'")
    n = 0
    for i in range(0, len(b64), chunk_size):
        js("window.__chunks.push(%s); return window.__chunks.length" % js_repr(b64[i:i + chunk_size]))
        n += 1
    return n

def upload_b64(sel, path, name, mime='application/pdf'):
    with open(path, 'rb') as f:
        b64 = base64.b64encode(f.read()).decode()
    n = push_chunks(b64)
    js_code = """(() => {
      const b64 = window.__chunks.join('');
      window.__chunks = [];
      const bin = atob(b64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      const file = new File([bytes], '%s', {type: '%s'});
      const dt = new DataTransfer();
      dt.items.add(file);
      const input = document.querySelector('%s');
      input.files = dt.files;
      input.dispatchEvent(new Event('change', {bubbles: true}));
      return {chunks: %d, files: input.files.length, name: input.files[0] && input.files[0].name, size: input.files[0] && input.files[0].size};
    })()""" % (name, mime, sel, n)
    return js(js_code)

# print(upload_b64('#resume', '/home/dan/Documents/job-search/outbox/<employer>/Resume-<applicant-surname>.pdf', 'Resume-<applicant-surname>.pdf'))
# -> {'chunks': 6, 'files': 1, 'name': 'Resume-<applicant-surname>.pdf', 'size': 155784}
# Verify staging: filename chip in body text + size == os.path.getsize(path).

# NOTES:
# - input.files reads the assigned FileList correctly here (unlike CDP
#   setFileInputFiles, where input.files reads empty and the UI chip is the proof).
# - GH upload UI: chips render under Attach groups; no Replace-morph on the new
#   embed UI observed — chip presence + byte-size is the verification.
# - Untested alternative on this form: pre-imported upload_file() helper — try it
#   first next session; fall back here if it double-fires or misses shadow DOM.
