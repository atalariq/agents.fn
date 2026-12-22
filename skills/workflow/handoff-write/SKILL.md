---
name: handoff-write
description: >-
  Records worktree state, check evidence, and the next action for another
  session. Use to write or update a task handoff in a file or task note.
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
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
   otherwise use the project's documented private handoff location. Match the
   destination to its reader: a local ignored path for sessions on this
   checkout, and a task note or issue for another machine or person. Do not put
   a handoff in a tracked path of a public repository unless the maintainer
   asks. Append a task note; replace an existing file only when asked to update
   it. If no approved destination is available, return the draft and say where
   saving was blocked. Leave staging and publication to the maintainer.

Done when the saved handoff can be read back, its path or task ref is reported,
and a fresh session can tell what changed, what was checked, who worked on it,
and what to do next.

## Gotchas

- Never reconstruct output from memory; copy the receipt or write `unknown`.
- A tracked path in a public repository is the wrong destination unless the
  maintainer asks for it.
- Leave staging and publication to the maintainer; saving a handoff is not
  permission to push.
