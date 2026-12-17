# Markdown handoff format

Use these headings for new handoff files. In a task note, keep the applicable fields and omit details already on the task. Repository identity travels across machines; the checkout path only locates a copy. Prefer workspace-relative paths and label any machine-local absolute path. Use paths relative to the worktree for changed files.

```markdown
# Handoff: <task title>

- Repository: <canonical URL or unambiguous slug; workspace name for non-repo work>
- Task: <project task ref, issue link, or none>
- Worktree: <path and anchor, e.g. `.` relative to workspace root>
- Branch: <branch, detached, or none>
- Revision: <HEAD at handoff; include the base if needed to locate committed changes>
- Session: <harness, native session ID if known, and actor if distinct>

## Outcome
<What was delivered and what state it is in now.>

## Changed files
- `<path>`: <what changed; committed, staged, unstaged, or untracked; note inherited edits separately>

## Checks
- `<exact command>` from `<path>`: <result, exit code if known, relevant output or accessible receipt>
- Not run: `<command or procedure>`: <reason>

## Remaining work
- <Unfinished item or dependency.>

## Maintainer-only steps
- <Exact command or action, location, and expected result.>

## Next action
<One action and the actor who can take it, or `none` if complete.>
```

Use `none` when a field does not apply and `unknown` when it could not be verified. Record the state the checks covered if it differs from the state at handoff. A result quoted from a prior note needs a source; missing output stays unknown.
