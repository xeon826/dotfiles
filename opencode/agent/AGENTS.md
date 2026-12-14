# agent/ — custom subagents

59 global OpenCode subagents (`agent/*.md`): 58 converted from
VoltAgent/awesome-claude-code-subagents (Claude Code format → OpenCode
frontmatter) plus purpose-built `form-filler.md` (thin directive wrapping
the `form-filling` skill; two-target self-update loop: form learnings →
skill §8/snippets, directive-level learnings → its own file).

- All are `mode: subagent` + `hidden: true`: invisible in the `@` picker and
  Tab agent list, absent from the subagent tool's catalog (hidden filtered
  from it), but still launchable by exact name — `hidden` is a visibility
  filter, not a launch gate.
- Every file pins `model: zai-coding-plan/glm-5.3-flash`. Without a `model`
  field a spawned child falls back to OpenCode's global default model — a
  blocked openrouter model (`inclusionai/ling-3.0-tiny` via antdigital).
  Never omit it.
- `commander.md` is GENERATED — never hand-edit. Rebuild with
  `scripts/gen-commander.mjs` after adding/changing any agent file (rebuilds
  from `scripts/commander.template.md` + roster frontmatter `description`
  fields).
- No `tools` fields on any agent.
- Conversion provenance: Chrome MCP references → agent-browser;
  Computer-Use/JSON-protocol blocks removed; references to Claude-Code-only
  memory/orchestration agents (context-manager, agent-organizer,
  workflow-orchestrator…) pruned. Integration sections are complete within
  the installed roster.
