# wd12 NEVER-RETRY (current tenant state): <employer> Create Account + password reset broken tenant-side

this cycle, <tenant>.wd12.myworkdayjobs.com, Workday build 2026.48.44.

**Do NOT retry blind.** Create Account and password-reset Submit on this tenant
fired handlers but **ZERO network requests left the page** — fetch + XHR both
instrumented, both empty; 7 dispatch strategies tried (see `wd12/01` ladder); no
captcha, no JS errors; one "Uncaught Failed to fetch". Suspected mid-rollout —
**retry only after the tenant self-heals** (re-verify with a network-instrumented
submit probe) **or a different route into the tenant is found**.

**Apply Manually does NOT bypass** — its step 1 is the same Create Account gate.

Escalation: human hands (Josh) — pending human confirmation whether manual clicks
also fail.
