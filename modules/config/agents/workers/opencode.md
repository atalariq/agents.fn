---
name: opencode
installed: opencode
role: review-and-precision
---

```yaml
invocation: opencode run --auto --title <handle> "<prompt>"
structured_output: --format json
model_override: -m <provider>/<model>
resume: --session <id> | --continue
```

**Capability.** Review with diff-level attention, surgical edits, and sessions
where the owner is present and wants a plan before any write. Its `plan` mode is
the only hard read-only guarantee in this fleet.

**Limits.**

- `--auto` auto-approves every permission that is not explicitly denied. Only run
  it with `--auto` inside a worktree with a scoped task, never against a checkout
  with uncommitted owner work.
- Session state is local. A resumed session is a convenience, not durability;
  resumption across hosts relies on the tracker, not on the session id.

**When not to use it.** Volume. Attention is the scarce resource here; a bulk job
that nobody reads should go to `codex`.

**Verify.** The caller runs the task's `verify` command and reads the diff.
