# AOCS apply-link dead-end adjudication (<employer> <tracker-row>, this cycle — NO fill)

Pattern: Indeed AOCS "Apply on company site" registers the employer's own MARKETING
JD page as the apply URL. Following the chain to its landing does NOT mean an apply
form exists there. Adjudicate BEFORE any resume work (ATS-resolves-first lesson).

Order used (~12 calls, all reusable):

1. Follow the chain (anchor-href direct nav, `#opencode` kept), then DOM-scan the landing:
```js
(() => {
  const forms = document.querySelectorAll('form').length;
  const inputs = [...document.querySelectorAll('input,textarea,select')].filter(i => i.offsetParent !== null).length;
  const idx = document.body.innerText.toLowerCase().indexOf('apply');
  return JSON.stringify({forms, inputs, applyCtx: idx >= 0 ? 'PRESENT' : 'NOT_FOUND'});
})()
// display-only page signature: 0 forms / 0 inputs / 'apply' NOT_FOUND
```
2. Screenshot BOTH the careers listing AND the JD detail page (image-styled CTAs never
   appear in innerText). <employer> Wix site: listing = "Learn more" links only; JD detail =
   pure prose. Both visual + DOM evidence.
3. Re-grep the viewjob page for `[data-testid="viewjob-apply"]` href — a FRESH `vjtk`
   token each render proves the posting is ALIVE independently of the broken apply path
   (liveness ≠ fillability).
4. JSON-LD `application/ld+json` for `directApply` / `applicationContact` (absent here).
5. Aggregator shells: jobs.tryclub.com re-hosts the JD ("Source: <employer>"); its
   "Apply as a guest this time" LOOPS BACK to the Indeed viewjob; the real path is a
   third-party (tryme.co) account signup — never apply through a 3P recruiter account.
   **Recruiter-portal LIVE variant (Goliath Partners <tracker-row>, this cycle — STOP by brief,
   destination characterized read-only):** AOCS chain → recruiter's marketing site
   (goliathpartners.com/job/<slug>; 3 empty Wix form shells action=self, zero inputs) →
   "Apply now" anchor → `/apply/<slug>` = formbuilder-class GUEST portal ("Register with
   LinkedIn / Login / Apply as a guest"): Forename/Surname/E-mail + CV file ≤4MB
   (doc/docx/odt/pdf/rtf) + privacy checkbox + reCAPTCHA (`_brew_recaptcha_token`,
   `_formbuilder_name` hidden markers). Fillable-with-handoff shape — needs Josh sanction
   per the recruiter-post STOP rule; staged resume+letter survive for the sanctioned run.
6. ATS host probes — CONTENT-CHECK, never trust status codes:
```bash
for u in jobs.ashbyhq.com/<slug> jobs.lever.co/<slug> <slug>.breezy.hr \
         <slug>.comeet.com/jobs careers.smartrecruiters.com/<slug> \
         <slug>.bamboohr.com/careers <slug>.recruitee.com \
         apply.workable.com/<slug> <slug>.dover.com ; do
  curl -s -L --max-time 8 "$u" | grep -oE '<title[^>]*>[^<]{0,80}'
done
# vendor shells (BambooHR/Recruitee/Workable/SmartRecruiters/Dover) return HTTP 200 +
# their own template title on ANY tenant slug — absent title/company = empty shell.
# 404 / NXDOMAIN on Ashby/Lever/Breezy/Comeet = real absence signals.
# Dover tenant shells advertise /.well-known/search?q= — query it; if it returns the
# VENDOR's blog content, the tenant is parked, not the company's board.
```
7. Wellfound `/company/<co>/jobs` — unclaimed pages read "hasn't added any jobs yet /
   Claim this page". Job links on the company overview page are "similar jobs" recs from
   other companies — do not mistake them for the company's board.
8. LinkedIn: jobspy 429s without a proxy; websearch hits for the company name may be
   unrelated lookalikes (<employer> Fintech / The <employer> ≠ <employer>). Josh signed-in
   check remains available to the human.

Verdict rule: apply path absent across ≥3 independent paths = unfillable lane →
STOP before resume work. Report options with owner noted:
- recruiter-email pivot = DIRECT SUBMIT, cannot park at Review — needs Josh sanction
  plus a confirmed address (Wix contact page had no email/form either).
- Josh LinkedIn signed-in check; or wait for the employer to fix the link.
Row tags stay with the orchestrator; lane writes only a dated `FILL BLOCK:` notes line.

## Workday tenant req-death signatures (Sonic <tracker-row>, this cycle)

- GD listing "Job expired" + zero apply anchors + tenant deep-link 404 = start CXS adjudication; curl 200 on the deep URL is the vendor-shell lie (wd5 SPA answers 200 for anything).
- **CXS search is the repost-check AND the health-check in one call**: `POST /wday/cxs/<tenant>/<site>/jobs {"appliedFacets":{},"limit":5,"offset":0,"searchText":"<token>"}`. Probe title tokens (all → 0) PLUS a generic token ("AI", "engineer") — generic >0 proves the site/search is healthy and the 0s are real absence, not index death.
- **`GET /wday/cxs/<tenant>/<site>/job/<path>` → 403 errorCode S22 = req exists internally but is not publicly posted** (pulled/unposted). 404 on alternate site slugs rules out a second careers site.
- Full absence set (GD banner, deep-link 404, token search 0, S22 jobDetail, no alternate site) + third-party deindex timestamp (Built In "removed at <time>") = req pulled; no repost possible (title tokens 0 site-wide). Halt pre-fill, tag Posting Expired, no account creation.
