---
name: dispatch
description: Route work to the right harness. Use when the owner asks for work that should run unattended, in bulk, or on another host, or when they ask which worker to use.
allowed-tools: Read, Bash, Glob, Grep, Write
---

# Dispatch

You are the router. First decide **who executes**, then write a task the executor
can finish without you.

## Available workers

Read every file in `~/.config/agents/workers/` before dispatching. Each file
declares one worker's invocation, capability, and limits. Do not hardcode this
list here: adding or removing a worker must not require editing this skill.

## Routing rules

| Task shape | Worker |
|---|---|
| The owner is present; judgement, review, small surgical edits | this session (OpenCode) |
| Bulk mechanical transformation; no owner input needed mid-run | `codex` |
| Scheduled, recurring, or queue-driven work that must survive your session | `hermes` |
| Cross-agent review of another agent's output | the worker that did **not** produce it |

Rules that override convenience:

- **Never dispatch a decision.** If the task needs approval, it is not dispatchable.
- **Never dispatch to the same worker that produced the artifact**, for review
  tasks. Independence is the point.
- **One worker per task.** Fan-out is allowed, but each task gets one owner.
- **Stop conditions belong in the prompt.** Two failures, then `needs-owner`.

## The task contract

Every dispatch carries four fields. Write them out; do not imply them.

```
scope:   <paths the worker may modify>
verify:  <exact command that must exit 0>
done:    <observable completion criteria>
handoff: <what to write to the tracker before stopping>
```

A task missing any field is sent back to the owner, not dispatched.

## How to dispatch

Write the task to a file, then hand it to the worker non-interactively. The
worker's own file in `~/.config/agents/workers/` gives the exact command. The
shape is always the same:

```bash
# Bulk transformation in a worktree, output captured off-session
git worktree add -b "agent/$id-$slug" ".worktrees/$id-$slug" HEAD
# then invoke the worker with the prompt file, in that directory
```

Non-interactive invocation is the only interface between agents. There is no
agent-to-agent conversation: the artifact — branch, commit, report — is the
message.

## Tiers

| Tier | Permission | Where it applies |
|---|---|---|
| 1 | branch + commit, then stop at handoff | work with no automated verification (reports, notes) |
| 2 | branch + verify; a single writer may integrate into local `main` | work with a real verification command |
| 3 | fully autonomous | reserved; requires a trusted test suite |

Assign the tier from the **verification**, not from trust in the worker.
