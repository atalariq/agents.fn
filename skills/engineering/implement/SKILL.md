---
name: implement
description: Implements the smallest safe code or configuration change for an agreed plan. Use for "implement this plan", "build this brief", "apply this fix", "simplest solution", or "yagni" once the intended behavior is known.
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
---

# Implement

1. **Read the plan and the repo.** Name the goal, the write scope, the
   decisions already made, and the proof. Read the repository instructions and
   the files in scope. Inspect the working diff for existing edits. Keep one
   writer per scope; if another writer owns the same paths, stop and report it.
   Then load the references for the change. Always read
   [general](references/general.md). Read one language file per language in
   scope: [rust](references/lang-rust.md), [go](references/lang-go.md),
   [typescript](references/lang-ts.md), [python](references/lang-python.md),
   [shell](references/lang-shell.md), [nix](references/lang-nix.md). Read one
   role file per layer the change touches: [backend](references/role-backend.md),
   [devops](references/role-devops.md), [security](references/role-security.md),
   [sre](references/role-sre.md), [platform](references/role-platform.md).
   A language outside this list is that project's concern; read its own style
   guide there rather than carrying a copy here.
2. **Check the plan against the code.** Confirm the paths, commands, and
   assumptions still exist. If the plan is wrong about a fact, fix the plan or
   report the mismatch before editing. If a better approach still meets the
   same scope and proof, record why and continue.
3. **Make the smallest complete change.** Trace the real entry point and
   affected callers. Before adding code, take the first option that fully
   works: skip what does not need to exist; reuse a helper, component, or
   pattern the codebase already has; use the standard library or a platform
   feature; use an installed dependency; write one line a reader gets at a
   glance; otherwise the minimum that works. Include the callers and setup the
   change needs. Preserve behavior outside the plan. Never trim validation at
   trust boundaries, error handling, security, or accessibility to make the
   change smaller. If the fix needs a wider scope, stop and explain why before
   expanding it.
4. **Inspect your own work.** Trim dead branches, needless wrappers, and
   comments that narrate the code. A deliberate shortcut leaves one comment,
   `shortcut: <the limit>, <when to upgrade>`, so it cannot quietly become
   permanent. Keep cleanup inside your hunks. Leave unrelated refactors for
   another task.
5. **Prove it.** Run the plan's proof through the real entry point. Run the
   focused checks again after cleanup. If a check cannot run, say so and name
   the criterion left unproven. Do not add tests the plan did not ask for
   unless the changed behavior has no coverage; add the smallest one that
   exercises the behavior. Leave push, activation, and deployment to the maintainer.

Finish with the change and its paths, the commands and relevant output, and any
known gaps. A patch by itself is incomplete.

## Without a working copy

This skill needs a filesystem and a shell. In a chat that has neither, say so
once and then return a proposed diff with the checks it would need. Never
describe a change as applied, and never invent command output. A patch nobody
ran is a proposal, and calling it done is the one thing this skill cannot
tolerate.

## Gotchas

- Reading the plan is not checking it: confirm paths, commands, and assumptions
  still exist before editing.
- A smaller diff that drops validation, error handling, security, or
  accessibility is not the smallest complete change.
- `shortcut:` comments are for deliberate limits with an upgrade trigger, not a
  way to hide unfinished work.
