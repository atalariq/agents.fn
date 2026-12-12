---
name: codex
installed: codex
role: builder-bulk
---

```yaml
invocation: codex exec -C <worktree> "<prompt>"
prompt_from_stdin: codex exec -C <worktree> - < <prompt-file>
review: codex review -C <worktree>
result_capture: -o /path/last-message.md
model_override: -m <model>
```

**Capability.** Bulk mechanical transformation: codemods, sweeping refactors,
translation batches, test backfill. Designed for unattended runs, so it is the
right worker for work measured in hundreds of files.

**Limits.**

- Has a provider usage quota. When it is exhausted the run fails without warning;
  the task must then be resumed by another worker from the handoff, not retried.
- Runs inside its sandbox. If the task needs network or paths outside the
  worktree, say so in the prompt instead of widening the sandbox silently.
- `--skip-git-repo-check` exists but should not be needed: always run inside a
  worktree.

**When not to use it.** Decisions, review of its own output, anything ambiguous
enough that a wrong batch is expensive to unwind.

**Verify.** The caller runs the task's `verify` command. `codex review` is a
second opinion, not proof.
