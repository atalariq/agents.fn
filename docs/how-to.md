# How to choose a path

The index for this repository's documentation. Pick the page by the question
you have, not by the order it is listed.

- **One small change, start to finish** → [tutorial.md](tutorial.md)
- **Which planning skill, and do I need Plan Mode?** → this page, below
- **What each skill is for, and how routing works** → [reference.md](reference.md)
- **Why the gates exist and what they do not promise** → [explanation.md](explanation.md)
- **Approve once, dispatch, and carry the task to another machine** → [approved-work.md](approved-work.md)
- **Coordinate a change across people and agents** → [multiplayer.md](multiplayer.md)

## Skill or Plan Mode first?

No skill requires Plan Mode. Plan Mode is a read-only boundary Pi enforces; a
skill is a procedure the agent follows. They compose, in either order.

| Situation | Start with | Why |
| --- | --- | --- |
| The outcome is still unclear | `ideation` | Explore before naming a solution. |
| Two or three options are already named | `decide` | Compare what exists; do not generate more options. |
| A plan has open decisions or dependencies | `grilling` | Resolve independent decisions in rounds; defer questions that depend on an answer. |
| The decision is closed and needs testable acceptance | `to-spec` | Turn the decision into criteria a check can fail. |
| A spec needs slices with one writer each | `to-tickets` | Split by scope, not by file count. |
| The change is small and already clear | `implement` or `tdd` | Do not run a planning ritual over a one-file fix. |
| A bug's cause is unknown | `diagnose` | Reproduce and isolate before proposing a fix. |

**Plan stage** is a way of thinking; you can do it in normal mode with the
write tools available and simply not use them. **Plan Mode** is Pi's read-only
mechanism for exploration and for locking a multi-file change, a migration or a
risky option before any write. Use Plan Mode when a wrong first write would be
expensive, when several files or hosts are involved, or when the owner wants to
approve the shape before the work.

Inside Plan Mode you can still run `to-spec` on what you found; it returns a
draft and writes no file. Save the draft after leaving Plan Mode. Plan Mode
outranks every other instruction, including `ship`.

## Running a grilling interview

Use `grilling` when there is a plan to interrogate. `/skill:grill-me` is its
manual alias in Pi. The interview first checks facts from available sources,
then asks a short round of independent questions with a recommended “yes” for
each. It waits for your answers and recalculates what can be asked next. A
question whose recommendation depends on an earlier answer waits for a later
round.

“Yes” to a question settles that decision only. At the end, the interview
summarizes the scope, acceptance checks and any deferred risks, then asks you
to confirm the plan separately. It does not start implementation. In Pi Plan
Mode, use [free discussion](pi-loadout.md#plan) for the interview; confirmation
does not lift Plan Mode's read-only boundary.

## Shipping a change

`ship` is manual: run it yourself (`/skill:ship` in Pi). When invoked, it reads
the latest artifact on the branch, then runs the model-invokable steps that
artifact needs, stopping at the gates below. A small patch that is already
clear goes straight to `implement`/`verify`; a bug that is not understood
starts at `diagnose`; a diff that is ready to review is not re-implemented.

`ship` stops, and hands back to you, when:

- the next step would change the scope of the request;
- the evidence needed for the next step is missing;
- the step needs an owner-only action (push, activate, deploy, secret edit);
- the work reaches its final checkpoint.

Other manual-only skills stay manual: `ship` will name them and stop rather
than running them. The routing table is in [reference.md](reference.md).

## Adding a skill

Add one directory under `modules/skills/<slug>/` with a `SKILL.md`. The
frontmatter needs `name` and `description`; add
`disable-model-invocation: true` if the skill must not be chosen by a model.
`python3 scripts/check-skills.py` validates the shape. Keep the physical
directory and the `/skill:<name>` slug, even when the skill is listed under a
category in [reference.md](reference.md): installers, relative links and Pi's
deduplication depend on both.
