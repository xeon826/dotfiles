# Lever — location typeahead + upload staging proof (2026-11-30, Safe Security fill)

## Location typeahead (Google Places, lazy)

Playwright-style `fill` alone leaves `selectedLocation` empty, and Lever clears
uncommitted text on blur. Working path:

1. Real keystrokes into `input#location` (focus + insertText / per-char typing —
   not synthetic value-set).
2. **Wait out the lazy Google Places load** before concluding failure. Note:
   `google.maps` may read as "missing" while Places still functions (lazy-load
   timing) — never kill an optional-field attempt on one early probe.
3. Verify the `#selected-location` JSON payload, NOT the visible input text.
4. Re-probe after a debounce before declaring failure (dropdown commit lands late).

## Resume-upload staging proof

Hidden hint templates ("Couldn't auto-read resume.") persist in the DOM after a
successful upload — they are NOT failure evidence. Real proof is ALL of:

- `resumeStorageId` assigned (in page state)
- visible "Success!" label
- filename chip rendered

Upload path: `agent_browser_upload` MCP on `input#resume-upload-input` (files
param) — PROVEN byte-exact 2026-11-30 (validates `lever/02` upload line).
