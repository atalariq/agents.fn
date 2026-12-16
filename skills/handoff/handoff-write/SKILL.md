---
name: handoff-write
description: >-
  Records worktree state, check evidence, and the next action for another
  session. Use to write or update a task handoff in a file or task note.
---

# Write a handoff

1. **Collect.** Verify the checkout and task identity. Distinguish work done in
   this session from inherited edits. Copy exact commands, outcomes, and
   relevant output from available receipts. Label prior reported results with
   their source and unrun checks with their reason. Use `unknown` for missing
   evidence; never reconstruct output.
2. **Write.** Use the [handoff format](references/handoff-format.md). Include
   the plan path or a short restatement of the goal, the proof, and the
   decisions already made. Pick one next action and name who can take it. Give
   maintainer-only steps with the exact command or action, where to perform it, and
   the expected result when known. Keep credentials, private logs, and runtime
   state out of the handoff.
3. **Save.** Use the requested destination if project policy allows it;
   otherwise follow the project's documented private handoff location, such as
   a note on the explicitly named project task. Append a task note; replace an
   existing file only when asked to update it. If no approved destination is
   available, return the draft and say where saving was blocked. Leave staging
   and publication to the maintainer.

Done when the saved handoff can be read back, its path or task ref is reported,
and a fresh session can tell what changed, what was checked, who worked on it,
and what to do next.
