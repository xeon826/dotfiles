# LinkedIn recruiter-contact lookup (read-only lane)

Goal: find the owner/recruiter of a req (portal-defect reporting, post-apply follow-up discovery).
RAILS: NO messages, NO connection requests, NO follows — navigation + reads + at most one
"Contact info" click. fills-Helium via MCP tools only; `#opencode` marker on EVERY URL;
own tab only (contested browser — `tab_switch` to your tab before every screenshot;
screenshots follow the daemon's ACTIVE tab, eyeball the returned image).

## 1. Who posted the req

- `https://www.linkedin.com/jobs/search/?keywords=<company>%20<role>#opencode`
  → redirects to `/jobs/search-results/?currentJobId=<id>&keywords=…`
- Read `document.querySelector('main').innerText` (a11y/`get text` are empty on LinkedIn
  SPAs). List cards carry company / title / location / posted-age; multi-city dupes of the
  same role are common — note which currentJobId is selected.
- Poster = "Meet the hiring team" module in the detail pane. Scan `a[href*="/in/"]`
  (href + name/title), climb ~6 ancestors for module text — the "Job poster" badge renders
  inside the link innerText. Also read the recruiter's About section on their profile: it
  usually states which function areas they own (corporate/IT vs clinical).

## 2. Profile card + screenshot

- Navigate the profile URL (+`#opencode`).
- `agent_browser_screenshot` returns `path` under `/home/dan/.agent-browser/tmp/screenshots/`
  — copy to `.staging/<employer>/<name>.png` via shell. Eyeball the returned image: sibling
  lanes can hold the active tab.

## 3. Contact info (email check)

- Direct `https://www.linkedin.com/in/<slug>/detail/contact-info/` 404s ("This page
  doesn't exist") — the detail route is DEAD; don't retry it.
- Working path: snapshot the profile → click the "Contact info" link ref → URL becomes
  `/overlay/contact-info/`. Content mounts ASYNC in body text; `[role=dialog]` /
  `.artdeco-modal` probes can read EMPTY even after the route lands — verify by sweeping
  `document.body.innerText` for the overlay segment + an email regex over the whole body.
- Common result: only the profile URL is visible (no email/phone/website fields rendered).
  Report "none visible"; never guess email patterns.

## 4. Company people search (company-page fallback)

- Company-slug guesses bounce to `/company/unavailable/` — don't burn retries on slugs;
  pivot straight to people keyword search:
  `https://www.linkedin.com/search/results/people/?keywords=%22<company>%22%20talent%20acquisition#opencode`
- `main.innerText` carries per card: name • degree / headline / location. Map profile
  hrefs via `a[href*="/in/"]` innerText (mixed with mutual-connection rows — filter).
- Classify by headline keywords: clinical/physician/staffing recruiters do NOT own
  corporate IT reqs — corporate-side TA (or the poster) does.

## 5. Glassdoor JD email check

- Row posting URL → open (+`#opencode`) → email regex over `document.body.innerText`
  (filter vendor domains: glassdoor/example/sentry). "Show more" expand button may be
  absent — the body sweep still covers all rendered JD text. No hit → "none visible".

## MCP typed-arg shapes (verified this run)

- `tab_switch` takes `tab` (NOT tabId); `wait_for_load` takes `state` (`"load"`) — `{}` errors;
  `screenshot` returns `path`; `eval` results unwrap at `response.data.result`.
- Snapshot ref names: the MCP wraps CLI refs — click takes `selector:"@eN"`.
