# Codex

Composer keys: Enter submits, Shift+Enter inserts a newline, and Ctrl+G opens
the external editor. Navigate multi-line prompt history with Up/Down; Home/End
move within the current line.

Codex is an interchangeable harness. Apply shared rules from
`../agents/GLOBAL.md` and private repository rules from the repository root
`AGENTS.md`. Which conditions this adapter can enforce, and which it cannot, is
recorded in `docs/how-to.md` and `docs/reference.md`.

- Use `codex exec -C <worktree> "<prompt>"` for dispatched work. Finish the
  authorized slice and write its tracker handoff; commit only when authorized.
- Prefer one coherent patch over many small ones, and keep the tree buildable
  between commits.
- If a maintainer-only decision or capability is required, pause that slice and
  report the exact blocker and verified evidence.
- Your session state does not survive anything. The tracker and the branch are
  the memory.
