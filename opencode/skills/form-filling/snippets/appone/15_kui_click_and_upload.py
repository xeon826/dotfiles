# Use on: AppOne apply flows (apply.appone.com, Paychex-powered; Angular kui-* custom elements).
# PROVEN 2026-11-29 (NQS #131 — full wizard: auto-import, personal, education, references).
#
# Recipe A — kui_click: kui-* shadow roots are pass-through <slot>; native button
#   queries find nothing. Click the light-DOM child directly (host.querySelector('button')
#   or last child). The SLOT pointer-sequence dispatch also works for dialog buttons.
# Recipe B — appone_upload: CDP DOM.setFileInputFiles on the auto-import dialog's two
#   hidden file inputs (nodeIds[0]=resume, [1]=cover letter). input.files reads [1,1]
#   after set; the filename chips on wizard step 1 are the staging proof.
#
# VERIFICATION (final): URL /completed + POST /api/apply/v2/application/completeapplication
# 200 + "submitted successfully" page text. The wizard has NO review step — step-3
# forward button IS Submit.
#
# FIELD CONSTRAINTS: charset validator rejects parens AND slashes (letters/digits/
# hyphens/single-quotes/commas/periods/ampersands/spaces only); education degree
# inputs maxlength=50. Never trust parser company names — one substitution bug seen
# ("One Main Financial" for One Source Financial).

import json, time


def kui_click(text_pattern, scope='page'):
    """Click a visible kui-button whose text matches. scope='dialog' limits to the
    last kui-dialog on the page (auto-import OK/Cancel)."""
    code = """
(() => {
  let hosts = [...document.querySelectorAll('kui-button')]
    .filter(b => b.offsetParent || b.getClientRects().length);
  const dlg = [...document.querySelectorAll('kui-dialog')].pop();
  if (dlg) hosts = hosts.filter(b => dlg.contains(b));
  const host = hosts.find(b => new RegExp(PAT, 'i').test(b.textContent || ''));
  if (!host) return 'no kui-button matching ' + PAT;
  const clickEl = host.querySelector('button') || [...host.querySelectorAll('*')].pop() || host;
  clickEl.click();
  return 'clicked: ' + (host.textContent || '').trim().slice(0, 50);
})()
""".replace('PAT', json.dumps(text_pattern)).replace('const dlg', '' if scope == 'dialog' else 'const dlg = null; const dlg2')
    return json.loads(js(code))


def appone_upload(resume_path, cover_letter_path):
    """Set both hidden file inputs on the Resume auto-import dialog; verify chips."""
    doc = cdp('DOM.getDocument')
    root = doc['root']['nodeId']
    nodes = cdp('DOM.querySelectorAll', nodeId=root, selector='input[type=file]')
    ids = nodes.get('nodeIds', [])
    for nid, path in zip(ids, [resume_path, cover_letter_path]):
        cdp('DOM.setFileInputFiles', files=[path], nodeId=nid)
        time.sleep(1.5)
    time.sleep(2)
    probe = js('(function(){ var t = document.body.innerText; return JSON.stringify([t.includes(%R), t.includes(%C)]); })()'
               .replace('%R', json.dumps(resume_path.rsplit('/', 1)[-1]))
               .replace('%C', json.dumps(cover_letter_path.rsplit('/', 1)[-1])))
    chips = json.loads(probe)
    return {'resume_chip': chips[0], 'letter_chip': chips[1]}


def field_set(el, value):
    """AppOne text inputs bind via native setter + input/change/blur (Angular)."""
    code = """
(() => {
  const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  const el = %EL%;
  setter.call(el, %VAL%);
  el.dispatchEvent(new Event('input', {bubbles: true}));
  el.dispatchEvent(new Event('change', {bubbles: true}));
  el.dispatchEvent(new Event('blur', {bubbles: true}));
  return el.value;
})()
""".replace('%EL%', el).replace('%VAL%', json.dumps(value))
    return json.loads(js(code))


# Examples:
# kui_click('Apply')                       # landing header Apply (0x0 rect, still clickable)
# kui_click('OK', scope='dialog')          # auto-import dialog OK -> advances to /application/resume
# appone_upload('/home/dan/Documents/job-search/outbox/nqs/Resume-<applicant-surname>.pdf',
#               '/home/dan/Documents/job-search/outbox/nqs/CoverLetter-<applicant-surname>.pdf')
# field_set("document.getElementById('linkedIn')", 'https://www.linkedin.com/in/<applicant-linkedin-slug>')
