---
name: implement
description: Implements the smallest safe code or configuration change for an agreed scope. Use for “implement this ticket,” “build this spec,” or “apply this fix” once the intended behavior is known.
---

# Implement

1. Read the spec or ticket and the repository instructions. Name the expected
   behavior, the write scope, and the focused check that will demonstrate it.
   Inspect the working diff for existing edits. Keep one writer per scope; if
   another writer owns the same paths, coordinate before editing.
2. Trace the normal entry point and affected callers. Check whether removing
   redundant logic or reusing an existing path solves the problem before
   adding code. Write the smallest complete change, including necessary
   callers and fixtures. Preserve behavior outside the requested change.
   If the fix needs a wider scope, stop and explain why before expanding it.
3. Inspect your own hunks. Trim dead branches, needless wrappers, and comments
   that narrate the code. Keep cleanup behavior-preserving and inside those
   hunks; leave unrelated refactors for another task.
4. Run the focused checks through the affected entry point. Rerun them after
   cleanup. If a cleanup edit breaks a check, undo only that edit and rerun;
   preserve existing work. Leave push, activation, and deployment to the owner.
   Use `verify` when the task calls for full acceptance evidence.

Finish with the change and its paths, the commands and relevant check output,
and any known gaps. A patch by itself is incomplete.
