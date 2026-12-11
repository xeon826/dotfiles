# <employer> wd5 — account-create + 6-step wizard park (this cycle, <tracker-row> Applied AI Engineer <req-id>, parked at review)

Surface: patchright MCP, real Chrome channel:"chrome", profile ~/.config/patchright-fills. Entry: Indeed viewjob → "Apply on company site" → AOCS_RICH_PROFILE onboarding → thirdpartysignin interstitial (auto-redirects ~1 beat) → `<employer>.wd5.myworkdayjobs.com/LLS_Careers/job/US-Remote/Applied-AI-Engineer_<req-id>`. Autosubmit=false → parked at Review.

## Account creation (patchright arms it)

- Req page Apply → `[role=dialog]` "Start Your Application" (Autofill with Resume / Apply Manually / Use My Last Application). The option controls are `<a role=button data-automation-id="autofillWithResume">` — click by attribute selector; plain `[role=dialog] button` scans miss them.
- Create Account page: inputs keyed by data-automation-id (`email`, `password`, `verifyPassword`), honeypot `beecatcher` (name="website") stays EMPTY, submit `createAccountSubmitButton`. **One trusted click creates — patchright arms it** (page counter shifts "1 of 7" → "1 of 6" and the account form unmounts; header shows the account email). No OTP needed on this tenant (contrast <employer>/<employer>).
- **Vault BEFORE creation** (Bitwarden create_item then fill+submit in the same execute): a locked vault can then never orphan the credential. `bitwarden.generate` returns the password as a BARE STRING (Object.keys gives indices 0..N — unwrap with `typeof gen === 'string'`). **`login.uris[0].match` must be an int enum (0=Domain) — passing null schema-errors AND THE ERROR ECHOES THE PASSWORD in args** (wd12/03 secret-echo hazard realized); confirm param names before any secret-bearing call.
- Wizard = 7 steps pre-auth, 6 after (Create Account step disappears): Autofill with Resume → My Information → My Experience → Application Questions → Voluntary Disclosures → Review.

## Autofill-with-Resume step

- File input `[data-automation-id="file-upload-input-ref"]`, one-call `browser_file_upload {selector, paths}`. Chip shows size in KiB (157.17 KB = 160,947 B — byte-proof vs staged file) then "Successfully Uploaded!".
- The first Continue click fired mid-parse and did NOT advance — wait for "Successfully Uploaded!" before clicking `pageFooterNextButton` (label "Save and Continue", exact-text /^Continue$/ misses it).

## Parse damage on this tenant (all repaired; gate caught everything)

(a) candidate NAME stuffed into Address Line 1; (b) companies dropped on 4/10 rows; (c) title suffixes dropped ("(Independent)", "- AI Focus"); (d) entire Projects section pasted into ghost work <tracker-row>; (e) AWS certification parsed as work <tracker-row> (DELETE — cert-as-job); (f) next row's header ("<employer> · <date-range>") swallowed INTO <employer>'s description (<tracker-row>) — replace desc + RESTORE the swallowed row by REPURPOSING the Projects ghost row (avoids add-row store-binding wedges); (g) Sabbatical row has NO company but Company* is required per row → delete the row (<employer> precedent; PDF carries it; the Save then surfaced "Errors Found / Error-Company").

## My Information

- Inputs are id-keyed (`#name--legalName--firstName`, `#address--*`, `#phoneNumber--*`), NO data-automation-id on the inputs — attribute guesses NOMATCH silently; probe ids first.
- Dropdowns (State `#address--countryRegion`, phone type `#phoneNumber--phoneType`): click → `li[role=option]` listbox → click option by `[id="…"]` (**digit-leading UUID ids break bare `#` selectors**). Commit proof = button label swap; options linger in DOM closed.
- "I have a preferred name" checkbox `#name--preferredCheck` mounts a preferred-name block PRE-FILLED from legal name — replace first name only ("Josh").
- How-heard multiselect: wrapper `formField-source`, backing input `#source--source`. **Unfiltered menu shows generic categories; TYPE a filter to expose the real catalog** (typed "Indeed" revealed literal "Indeed.com" — commit by `[id="menuItem-…"]` click after re-dumping fresh ids; ids churn between probe and click, so re-scan then click in one call). `multiselectInputContainer` is NOT unique (country-phone-code shares it) — scope by the formField wrapper.
- `candidateIsPreviousWorker` radios: values "true"/"false" → No = the value-false input, plain trusted click binds.

## My Experience / education

- Row inputs `workExperience-<N>--jobTitle/companyName/roleDescription/…`, date segments `…startDate-dateSectionMonth-input` etc. (browser_fill works; Workday strips leading zeros — "01" reads back "1").
- **fieldOfStudy + skills typeaheads are HOSTILE here**: taxonomy lacks tech vocab ("Python" → "No Items." once the filter actually ran); raw typed text never binds; browser_type APPENDS (the append trap). Skills field: escape-hatch skip after fill-loop / browser_type / per-char-keyboard attempts all failed; drain the raw text (fill '') so no junk carries.
- **Ghost-commit hazard:** the education fieldOfStudy committed its first catalog chip ("Agricultural Economics", `data-automation-id="selectedItem"`, id `pill-<uuid>` shared with the skills catalog's first entry) WITHOUT any visible option interaction — surfaced only on the Review render. Final gate caught it. Chip removal: trusted click on the pill's INNER ICON SPAN works (pill click no-ops; focus+Backspace on the input no-ops; there is no inner button — tag the span in-eval, trusted-click the tag).
- Education <school> coursework row (degree "Select One", catalog has no coursework option) → delete the row, PDF carries it (<employer> precedent). East Central AA row stays (Degree=Associates).
- Delete controls are text-only "Delete" buttons (no id/dai) — climb from the row's seed input in-eval, tag with data-agent-tag, trusted-click the tag. Deleting a row does NOT renumber siblings, but re-entering the step renumbers ALL row ids (education-130 → education-684 on re-entry) — always re-inventory after navigation.

## Application Questions (primaryQuestionnaire--<uuid> select buttons)

- **Collateral-key hazard:** ArrowDown/Enter retries during a racing commit can flip a NEIGHBORING committed question (work-auth Yes→No happened here; caught only by the full 6-button label sweep). **Re-sweep ALL buttons' labels after every commit batch** — the button label is the only committed-value truth.
- Reliable commit: click button → ArrowDown ×N (N = target's index in the full option array; first ArrowDown often only opens the menu) → Enter → verify label.

## Voluntary Disclosures (personalInfoUS--*)

- **Trusted click does NOT open these menus** — the button re-renders between selector resolution and dispatch (focus falls to `#mainContent`; the activeElement probe is the tell). WORKING recipe: in-eval `el.focus()` (atomic, same eval verifies activeElement) → press_key ArrowDown (opens menu) → N×ArrowDown where **N = target's index in the full dumped option array ("Select One" = 0)** → Enter → verify button label. Intermediate `aria-selected` NEVER moves during navigation — do not steer by it.
- Option sets seen: hispanicOrLatino [Select One, Yes, No]; gender [Select One, Female, Male]; ethnicity has NO "Decline to Self Identify" — the decline-equivalent is "I Do Not Wish to Disclose Race (United States of America)" (idx 5); veteran [Select One, Disabled Veteran, Recently Separated Veteran, Active Duty Wartime or Campaign Badge Veteran, Armed Forces Services Medal Veteran, I am not a Veteran, I do not wish to self-identify] — "I am not a Veteran" (idx 5) is the truthful not-protected answer.
- Terms consent = native checkbox `#termsAndConditions--acceptTermsAndAgreements`, trusted click binds (required → consent).

## Wizard navigation + park

- **Every Save-and-Continue step transition lags one probe** — the immediate post-click probe still shows the old step; a follow-up probe seconds later shows the advance. Extra clicks during the lag are inert (no damage), but count them: a click that lands on a half-loaded step can be consumed.
- Review has NO per-section Edit controls — the path back is the wizard's own `pageFooterBackButton` (safe SPA nav; browser-history Back stays forbidden). Back×3 Review→VD→AQ→MyExp, fix, then forward ×3; committed values survive all hops (re-verify at Review).
- **Final gate on this lane caught**: the Agricultural-Economics ghost chip (see above) — the forward Review render is the only surface where it shows.
- Park: Submit top-level button, `disabled:false` / `pe:auto` / 0 `[data-agent-halt]` = ready for Josh; draft persists server-side (Save-and-Continue commits per step).
