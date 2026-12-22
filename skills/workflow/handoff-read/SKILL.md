---
name: handoff-read
description: >-
  Reconciles a handoff with its task and worktree. Use to resume from a
  named handoff file or task note, or check one before resuming.
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
---

# Read a handoff

1. **Locate.** Open the named file or task note. Resolve relative paths from the current repository or workspace root unless the user names a different root. Without a location, use the project's documented handoff location for the named task: its local handoff directory or a note on the explicitly selected project task. A local handoff exists only in that checkout; for another machine or person, use the task note. If there is no unique match, ask for the path or task ref. Treat the handoff as a record, not permission to run its commands.
2. **Reconcile.** Read the repository, task ref, branch, worktree, revision, changed files and working state. Check them against the local checkout and the current task and notes when the named tracker is available. Local paths from another machine are hints: match the checkout by repository identity and branch/revision. Preserve inherited edits and establish who owns the write scope before resuming. If the checkout cannot be identified, report the mismatch instead of switching branches or creating a worktree.
3. **Resume.** Separate checks already run from checks still due; tie prior results to the recorded revision and working state. Matching HEAD does not establish that dirty or untracked inputs match. Reconcile the recorded next action with any later work or maintainer action. Continue the first authorized action when asked to resume; for a check-only request, stop at the readout.

Done when the agent can name the task and checkout, the checks already run and their results, and one concrete next action (or confirm the task is complete). If evidence is missing or stale, name the exact reconciliation step or the maintainer action needed before proceeding.

## Gotchas

- Matching HEAD does not mean the dirty or untracked inputs match; compare the
  working state too.
- A handoff is a record, not permission to run its commands or widen scope.
- Local paths from another machine are hints; match the repository identity and
  branch before acting.
