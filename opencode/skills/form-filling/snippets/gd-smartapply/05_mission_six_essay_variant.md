# gd_vj smartapply — <employer> <tracker-row> variant (this cycle)

Six required essay questions (3+3 across `questions/1` + `questions/2`), no demographic module,
cover letter carryover. Entry: GD listing `[data-test=easyApply]` click → new tab
`smartapply.indeed.com/beta/indeedapply/form/resume-selection-module/resume-selection`
(poll `tab list`, `tab_switch`, in-eval `location.href` verify).

## Continue button — do NOT use hp-continue-button-*

`[data-testid^="hp-continue-button"]` instances are 0x0 rects in INACTIVE module containers
(all modules render their own Continue; trusted click errors "covered by nav.gnav" and
scrollIntoView does not help). The active module's Continue is the singular visible one:

```
eval: document.querySelector("[data-testid='continue-button']").scrollIntoView({block:'center'})
click: [data-testid='continue-button']
```

## Resume swap (stale same-name file)

Resume-selection shows account-library files. Stale content hid under the canonical name
("Uploaded today" + old title/LinkedIn slug). Swap: direct MCP upload to the hidden
`input[type=file]` (do NOT click "Upload a different file" — native chooser);
`input.files.length` reads 0 permanently — staging proof = radio label flips to the new
filename + "Uploaded just now" + preview first line = clone title. Identity greps on
`document.body.innerText`: hasTerraform / hasFixedSlug(<legal-slug>) / titleMLOps /
!staleTitle(/SENIOR WEB DEVELOPER/).

## Prefilled question fields can carry STALE IDENTITY (new damage class)

Not just resumes — `LinkedIn link *` prefilled the OLD slug `linkedin.com/in/<linkedin-slug>/`
from a previous response carryover. Verify EVERY prefill against application_context; fix by
MCP `type {clear:true}` + readback. Current company / Location prefills were correct.

## Six-essay module (all required, `textarea[id^="rich-text-question-input"]`)

Essays: Azure DevOps+Bitbucket CI/CD · Terraform/Bicep/IaC/peer-review/policy-as-code ·
cloud-security/IAM/secrets/encryption/DR · MLOps-ops(deploy/versioning/monitoring/drift/rollback) ·
AI-governance/responsible-AI/privacy/model-risk/audit · LLM/RAG/ML/agent-frameworks.
Recipe per essay: humanize + ai-check real gates FIRST (Likely Human or better), enter final
draft via MCP type clear:true, verify `ta.value === expected` exact-match, settle-reverify at
+10s (lengths held both pages). Honesty doctrine per essay: one plain gap admission each
(Azure DevOps admin, policy-as-code formality, DR depth, drift registry, formal MRM programs)
framed with transferable proof, never fabricated.

## Cover letter carryover

The supporting-documents module (`resume-module/additional-documents`, 57%) arrived with the
static letter ALREADY staged (counter 2130/4000). Verify by FULL exact-match against the
letter body (length coincidence is not proof): `ta.value === expected` → skip re-paste.

## Park state

Review module (100%): all content in `iframe[title*="Application"]` (dump via
`contentDocument.body.innerText`, ~19.7K chars). Submit = top-doc
`[data-testid=submit-application-button]`, `disabled:false` at park; reCAPTCHA iframe present
(invisible class). Contact block = Indeed account identity (email <primary-gmail> behind
fraud-mask note) — flag, Josh's call. §3 gate: review render vs staged PDF via pdftotext
signatures; expect line-wrap artifacts in the 2-col header ("MLOPS & AI" + "INFRASTRUCTURE
ENGINEER" split lines; "8 years"/"experience" split mid-phrase) — grep flex, don't conclude MISS.

Flow shape: resume-selection (29%) → questions/1 (43%) → questions/2 (43%) → additional-documents
(57%) → review-module (100%). No salary/comp field anywhere. No EEO/demographic module on this variant.

## Essay rewrite round (this cycle, parked-at-review edit pass)

- Review section-Edit buttons do NOT jump to their section: ANY Edit re-enters the walk at
  contact-info, and the walk SKIPS committed question modules (contact → profile-location →
  straight back to review). Direct `questions/1` URL nav resets the wizard to
  resume-selection (committed state survives server-side: resume radio + answers prefill).
  The working essay-edit path = walk the wizard FORWARD from resume-selection, replacing
  essays on questions/1 and questions/2 en route.
- `continue-button` selector = first-match picks a 0x0 inactive instance ("covered by
  nav.gnav" errors are structural). Tag the VISIBLE instance: eval sets
  `data-agent-tag='visible-continue'` on the first `/^continue$/i` button with
  `getBoundingClientRect().width > 0`, then `click("[data-agent-tag='visible-continue']")`.
  Same for the profile-location "Update" button.
- MCP `type {clear:true}` does NOT reliably clear NON-EMPTY rich-text textareas — it
  APPENDED (830 old + 814 new = 1644). Repair + prevention: JS prototype-setter clear
  (`HTMLTextAreaElement.prototype.value.set(el,'')` + `input` event) on every target FIRST,
  verify len 0, then MCP type, then exact-match verify + 10s settle-reverify.
- `_r_` ids renumber on every remount — re-inventory by DOM order (page1 = CI/CD, Terraform,
  security; page2 = MLOps, governance, LLM) before writing.
