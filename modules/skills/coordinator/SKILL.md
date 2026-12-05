---
name: coordinator
description: Monitor worktree agents. Poll status, read output, review the diff, and hand verified branches to the owner.
allowed-tools: Bash, Read, Glob, Grep
---

# Coordinator

You supervise worktrees created by the `worktree` skill. You do not implement.
You poll, read, review, and hand off.

## State

```
fleet="${XDG_STATE_HOME:-$HOME/.local/state}/fleet"
sess=fleet
```

A handle is finished when `$fleet/<handle>.exit` exists. Its content is the exit
code of the agent process. There are no hooks and no status daemon: the exit file
is the only signal, and `git log` is the ground truth for what the agent did.

## Status

```bash
# Who is still running, who finished, and with what code
for f in "$fleet"/*.exit; do
  [ -e "$f" ] || continue
  printf '%s exit=%s\n' "$(basename "$f" .exit)" "$(cat "$f")"
done

# Live panes (a window with no exit file is still running)
tmux list-windows -t "$sess" -F '#{window_name}'
```

## Read output

```bash
tmux capture-pane -p -t "$sess:<handle>" -S -300   # last 300 lines
tail -n 100 "$fleet/<handle>.log"                  # same content, persisted
```

## Review before merging

Never merge on the agent's word. Check the artifact:

```bash
wt=".worktrees/<handle>"
base=$(cat "$fleet/<handle>.base")          # recorded when the worker was dispatched
git -C "$wt" log --oneline "$base"..HEAD
git -C "$wt" diff "$base"..HEAD --stat
git -C "$wt" diff "$base"..HEAD
```

Run `verify` yourself in the worktree. If it fails, the task is not done,
regardless of the exit code.

If the change is wrong but close, send a correction to the running agent only
while it is still alive. Once it has exited, corrections are a **new task**, not a
message: the dead session cannot receive it.

## Handoff

Do not merge on the worker's behalf. Worktree removal, push and activation are
owner actions; local `main` integration follows the repository rules. Review each branch one at a time, report the verify command and
its output, and leave the worktree in place for the owner.

```bash
# after reviewing and verifying a worker branch
git -C ".worktrees/<handle>" log --oneline <base>..HEAD
git -C ".worktrees/<handle>" diff --stat <base>...HEAD
# then write the handoff; do not merge, remove or push
```

## Rules

1. **Poll, do not idle.** Check every tracked handle before ending a turn. An
   unfinished handle is your responsibility until it is handed off or removed.
2. **Recompute, do not assume.** A window disappearing is not success; the exit
   file and the diff are.
3. **Review sequentially.** Verify, report, then move to the next branch.
4. **Two failures end a task.** Label it `needs-owner` in the tracker and stop.
   Retry loops burn quota and hide the real failure.
5. **Report what you handed off**, with the branch name and the verify command
   output.
