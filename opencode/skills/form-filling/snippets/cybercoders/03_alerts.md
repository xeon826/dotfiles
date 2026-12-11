# CyberCoders job-alerts setup (account side) — /profile/job-alerts

First setup this cycle (row-adjacent task, <employer> account): 6 lane-catalog alerts
(AI Engineer / AI Platform Engineer / Machine Learning Engineer / LLM / Agentic AI /
Forward Deployed), all Remote + Daily.

## Surface

- `/profile/job-alerts` — "Showing N Job Alerts" + `div.add-job-alert` ("Create a Job Alert").
  Create/Edit share one modal: `.edit-job-alert.modal-container` ("Create Job Alert" /
  "Edit Job Alert" titles). Delete = per-row "Delete Alert"; Run = "Run this Job Search".
- ⚠️ **The modal's Keywords/Location inputs REUSE the header ids `#searchField` /
  `#locationField`** — bare-id selectors MISTARGET the header widgets. Scope:
  `.edit-job-alert.modal-container #searchField`.
- Alert Frequency select: `No Job Alert=0, Daily=1, Every Monday..Sunday=2-8, Weekdays=9,
  Weekends=10` — **Daily (freq_id 1) is the highest cadence** (no more-frequent option).
- Save control = `span.button.default` ("Save") inside `div.form-buttons` — NOT a `<button>`;
  the wizard's `a.form-save` anchor pattern does not exist here. Trusted MCP click on
  `div.add-job-alert` works for opening (JS dispatch sequences do NOT — its handler is
  trusted-gated).

## ⚠️ Defining trap: the modal inputs are DECOUPLED from the save model

The modal's keyword/location fields **never bind** — synthetic setter+events AND trusted
per-key typing both update the DOM while the save payload carries empty values. Confirmed by
fetch/XHR instrumentation: `kwAtSave: "AI Engineer"` in the DOM, POST body `sTerm:""`.
No suggestion lists ever mount (focused + typed + 3.5s waits). UI save→reopen-Edit shows
stored state still empty. **The UI path cannot create working alerts — do not retry it.**

## Working route: the site's own JSON endpoints from the authenticated page context

- **READ** (authoritative state + the id source):
  `GET /ccv5-user-profile/job-alerts?p=<personId>&buid=1` — returns the full alert array
  `{id, personId, sTerm, loc1, stateCode, freqId, isRemote}`. A bare GET **without params
  returns 400 "Invalid request"**. Discover personId/buid from any captured payload, or from
  the page's own fetch URLs (visible in `performance.getEntriesByType('resource')` after a
  reload, e.g. `.../applied-jobs?personId=…`).
- **UPDATE**: `POST /ccv5-user-profile/job-alerts/update`
  `{"personId":N,"jobAlert":{"id":N,"sTerm":"<kw>","alertName":null,"freq_id":1,"loc1":"Remote","state1":""}}`
  → 200 `{"jobAlerts":[…],"message":"success"}`.
- **CREATE**: `POST /ccv5-user-profile/job-alerts/add`
  `{"personId":N,"businessUnitId":1,"jobAlert":{"id":null,"sTerm":"<kw>","alertName":null,"freq_id":1,"loc1":"Remote","state1":""}}`
- All calls: `headers: {'Content-Type':'application/json'}, credentials: 'include'` from the
  page context. freq_id 1 = Daily.

## Diagnostics recipe (how the above was found)

1. Instrument `window.fetch` + `XMLHttpRequest.open/send` (capture url/method/body + status on
   load event), click the modal Save, read the captured POST — this reveals the endpoint, the
   payload model shape (`sTerm`/`loc1`/`freq_id`), the personId, and whether the model is empty.
2. Empty-model confirmation loop: Save → reopen "Edit Alert" → read `#searchField` value (the
   modal re-reads from the model, so stored state shows even when the DOM previously lied).
3. After API writes, **verify via the GET read endpoint, not the UI** — the UI kept rendering
   "Showing 2" across fresh reloads for ~2 min while the GET returned all 6 (SPA cache /
   replica lag). Hard-refresh may catch up.
4. ⚠️ Endpoint-discovery side effect: clicking Save on a captured create modal creates a REAL
   (empty) alert — clean it up via `/update` (get its id by opening ITS Edit modal and saving
   empty, then reading the second-captured update body) or by filling it with a catalog keyword.
