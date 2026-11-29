# Use on: wd5 My Experience step. Reconcile stored work rows against a source-of-
# truth resume (gmaj get_resume JSON) BEFORE trusting anything prefilled by
# "Use My Last Application" — prefills carry the OLD application's parse: stale
# titles (e.g. "Platform" left in), old dates, old prose with banned vocabulary.
#
# Pattern: build a fixes+descs JSON keyed by the row's company-input value,
# then scrub every row on both DOM copies (see 03_row_clone_scrub.py).
#
# JSON shape (write with the write tool, read here with json.load):
# {
#   "fixes": {"HealthyMe AI / Fraction": {"fixTitle": "Senior Machine Learning Engineer"},
#             "365 Retail Markets": {"fixFromMonth": "12"}},
#   "descs": {"DataBank": "Intro sentence.\n- bullet\n- bullet", ...}
# }
# Conversion rule for descs: take the resume's structured.description HTML,
# strip tags, prefix each <li> with "- ", join with \n. Plain text only.
#
# Reconcile checklist (diff stored rows vs resume):
#   1. Row count + company names        (resume work-history items)
#   2. Job titles per row               (tailoring may have renamed them)
#   3. From/To months                   ("current value is 8/2026" fields)
#   4. "I currently work here" checkbox (Present roles)
#   5. Description prose                (banned: own/owned/owning/owner/shipped/
#                                        shipping — scan with regex after scrubbing)
#
# Final scan for banned vocab across ALL visible textareas (run after scrubbing):
r = js("""
(function(){
  var bad = [];
  document.querySelectorAll('textarea').forEach(function(ta){
    if (ta.offsetParent === null) return;
    var v = ta.value || '';
    [/\\bown\\b/i, /\\bowned\\b/i, /\\bowning\\b/i, /\\bowner\\b/i, /\\bshipped\\b/i, /\\bshipping\\b/i].forEach(function(re){
      var m = v.match(re);
      if (m) bad.push(m[0] + ' @ ...' + v.slice(Math.max(0,m.index-40), m.index+40) + '...');
    });
  });
  return JSON.stringify(bad);
})()
""")
print("OWNERSHIP-SCAN:", r)
