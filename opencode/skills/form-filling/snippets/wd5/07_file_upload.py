# Use on: wd5 Resume/CV step (My Experience). Swap a stale prefilled resume chip for
# the staged PDF. PROVEN this cycle (<employer> R37059) with one correction:
# upload_file() DOUBLE-FIRED on wd5 — one call produced TWO identical attachments
# (visible as two chips on Review; recruiter-visible defect Josh caught).
# MANDATORY post-upload check: count button[data-automation-id=delete-file];
# if >1, click extras one at a time (scrollIntoView + FRESH rect each click —
# chips sit far below the fold), verify exactly 1 remains + work rows untouched.
# Both delete clicks are scoped by data-automation-id (never bare-text "Delete").
import json, time

RESUME = "/home/dan/Documents/job-search/outbox/<company-slug>/<Company>-<applicant-surname>-Resume.pdf"
EXPECT_KB = "150.87"   # bytes/1024 — fingerprint of the staged file; verify after upload

# 1) find the chip's scoped delete button (aria-label names the file — never click
#    a bare 'Delete' button: unscoped deletes have killed work rows before)
r = js("""
(function(){
  var b = document.querySelector('button[data-automation-id=delete-file]');
  if (!b) return 'BTN-NOT-FOUND';
  if (b.offsetParent === null) return 'BTN-HIDDEN';
  b.scrollIntoView({block:'center'});
  var rc = b.getBoundingClientRect();
  return JSON.stringify({x: rc.x+rc.width/2, y: rc.y+rc.height/2, aria: b.getAttribute('aria-label')});
})()
""")
print("DELETE-BTN:", r)   # confirm aria-label matches the stale filename before clicking
d = json.loads(r)
click_at_xy(int(d["x"]), int(d["y"]))
time.sleep(1.5)

# 2) verify chip gone
r2 = js("""
(function(){
  var still = null;
  document.querySelectorAll('div,span,p').forEach(function(e){
    if (still) return;
    if (e.childElementCount === 0 && /<applicant-surname>-Resume\\./.test(e.textContent||'')) still = e.textContent;
  });
  return JSON.stringify({chipStillThere: !!still,
    uploadInputPresent: !!document.querySelector('input[data-automation-id=file-upload-input-ref]')});
})()
""")
print("AFTER-DELETE:", r2)

# 3) upload the staged file via the harness helper (bytes never transit js() —
#    a ~200KB b64 string through js() breaks the line protocol; cdp() cannot do
#    DOM.setFileInputFiles: sessionId error)
r3 = upload_file("input[data-automation-id=file-upload-input-ref]", RESUME)
print("UPLOAD_CALL:", r3)
time.sleep(3)

# 4) verify chip filename + SIZE FINGERPRINT
r4 = js("""
(function(){
  var out = [];
  document.querySelectorAll('div,span,p,li').forEach(function(e){
    var t = e.innerText || '';
    if (/<applicant-surname>-Resume\\./.test(t) && t.length < 120 && out.length < 3 && t.indexOf('KB') !== -1) out.push(t.replace(/\\n+/g,' | '));
  });
  return JSON.stringify({chips: out});
})()
""")
print("CHIP-DETAIL:", r4)   # expect "<Company>-<applicant-surname>-Resume.pdf | <EXPECT_KB> KB | Successfully Uploaded!"
