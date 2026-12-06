---
name: handoff-write
description: >-
  "Write a handoff file" or "update the handoff file".
  Records worktree state, check evidence, and the next action in a Markdown
  checkpoint for another session.
---

# Write a handoff

1. **Collect.** Verify the checkout and task identity. Distinguish work done in this session from inherited edits. Copy exact commands, outcomes, and relevant output from available receipts. Label prior reported results with their source and unrun checks with their reason. Use `unknown` for missing evidence; never reconstruct output.
2. **Write.** Use the [handoff format](references/handoff-format.md). Pick one next action and name who can take it. Give owner-only steps with the exact command or action, where to perform it, and the expected result when known. Keep credentials, private logs, and runtime state out of the file.
3. **Save.** Use the requested repo-local or workspace path if project policy allows it; otherwise use the project's documented private handoff location. If there is no convention, use `.handoffs/<task-ref-or-slug>.md` under the workspace root when it is outside source control or already ignored. If no private destination is available, ask for one. Replace an existing handoff only when asked to update it. Leave staging and publication to the owner.

Done when the saved file can be read back, its path is reported, and a fresh session can tell what changed, what was checked, who worked on it, and what to do next.
