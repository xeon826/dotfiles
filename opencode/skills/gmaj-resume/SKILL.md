---
name: gmaj-resume
description: >
  Resume surface routing via the gmaj MCP servers: "my resume" means the
  master resume (isMaster) in gmaj-local, gmaj-prod is the live
  givemeajob.ai instance for job-search work, and the title rule + degree
  screening live in resumai-next's playbook. Load when touching resumes,
  job-search, or application data.
---

# Resume — gmaj MCP

- "my resume" (no qualifier) = the **master resume** (`isMaster`) in the **gmaj-local** MCP server. Its resume tools default to the master when `resume_id` is omitted — omit the id rather than looking one up.
- `gmaj-prod` is the production instance of the same application (givemeajob.ai); the live job search runs on it. Job-search/application work defaults to **gmaj-prod**; gmaj-local is dev/scratch.
- Title rule + degree screening live in resumai-next `.operator/job-search-playbook.md`.
