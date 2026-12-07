<!-- CODEGRAPH_START -->
## CodeGraph

In repositories indexed by CodeGraph (a `.codegraph/` directory exists at the repo root), reach for it BEFORE grep/find or reading files when you need to understand or locate code:

- **MCP tool** (when available): `codegraph_explore` answers most code questions in one call — the relevant symbols' verbatim source plus the call paths between them, including dynamic-dispatch hops grep can't follow. Name a file or symbol in the query to read its current line-numbered source. If it's listed but deferred, load it by name from tool search.
- **Shell** (always works): `codegraph explore "<symbol names or question>"` prints the same output.

If there is no `.codegraph/` directory, skip CodeGraph entirely — indexing is the user's decision.
<!-- CODEGRAPH_END -->

## Composer keys

Enter submits, Shift+Enter inserts a newline, and Ctrl+G opens the external
editor. Up/Down navigate multi-line prompt history; Home/End move within the
current prompt line.

## Docs

Shared rules are in `../agents/GLOBAL.md`. Skill categories, the `ship` routing
table and the model policy are in `docs/reference.md`.

## Local workflow

Shared rules are in `GLOBAL.md`; private repository specifics are in the root
`AGENTS.md`. In a repository checkout, read `docs/internal/agents.md` and
`docs/README.md` for parallel coordination, handoffs and TUI behavior. Those
are repository paths, not paths relative to this deployed profile.
