# Use on: Dayforce CANDIDATEPORTAL file uploads (Resume / Cover Letter / Additional
# Documents `INPUT[file]` fields). PROVEN this cycle (MoneyGram req 677 — both PDFs).
#
# Recipe: CDP DOM.getDocument -> DOM.querySelector -> DOM.setFileInputFiles.
# The Runtime.evaluate + DOM.requestNode objectId path FAILS here ("Could not
# find node with given id") — go through the document root.
#
# VERIFICATION TRAP: AntD Upload consumes the change event and CLEARS the input,
# so el.files reads EMPTY after a SUCCESSFUL upload — input.files is NOT proof of
# failure. The staging proof is the UI chip: the filename renders in the section
# text and the button morphs to "Replace Resume"/"Replace Cover Letter".
#
# NOTE vs snippets/README ledger: the wd5-era ledger records DOM.setFileInputFiles
# failing with a sessionId error — that was the agent-browser surface. In
# browser-harness against real Chrome (157) the DOM.* domain works fine. Keep the
# two surfaces straight before declaring a CDP domain dead.

import json, time

def dayforce_upload(input_id, path):
    doc = cdp('DOM.getDocument')
    root_id = doc['root']['nodeId']
    node = cdp('DOM.querySelector', nodeId=root_id, selector='#' + input_id)
    nid = node.get('nodeId')
    if not nid:
        return "querySelector miss for #" + input_id
    cdp('DOM.setFileInputFiles', files=[path], nodeId=nid)
    time.sleep(1.5)
    name = path.rsplit("/", 1)[-1]
    chip = js('(function(){ var t = document.body.innerText;'
              ' return "chip=" + t.includes(' + json.dumps(name) + '); })()')
    replace = js('(function(){ var b = [...document.querySelectorAll("button")].some(function(x){'
                 ' return /Replace (Resume|Cover Letter)/i.test(x.textContent||""); });'
                 ' return "replaceBtn=" + b; })()')
    return name + " -> " + str(chip) + " " + str(replace)

# Example:
# dayforce_upload("jobPostingApplication_files_resume", "/home/dan/Documents/job-search/outbox/moneygram/Resume-<applicant-surname>.pdf")
# dayforce_upload("jobPostingApplication_files_coverLetter", ".../Cover-Letter-<applicant-surname>.pdf")
