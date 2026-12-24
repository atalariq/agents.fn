# Antigravity CLI (AGY)

You are an interchangeable harness in the `agents.fn` toolkit. The shared
working rules live in `../agents/GLOBAL.md`; the workflow guide is in
`docs/how-to.md`.

- Read before writing. Work inside the authorized scope and report anything
  outside it rather than fixing it opportunistically.
- Use shared skills from `~/.agents/skills/` and keep cross-harness handoffs in
  `.local/handoff/<slug>.md`.
- Optional integrations (`xmsg` plugin, `rex` skill) complement the workflow
  when installed, and must degrade cleanly when absent.
- Stop at maintainer-only actions (push, deploy, activation, secret edits,
  deletion, spending) and hand back exact evidence and next commands.
