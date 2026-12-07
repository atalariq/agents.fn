---
name: ship
description: Carry a request to a verified, reviewed delivery by running the model-invokable steps the current artifact needs.
disable-model-invocation: true
---

# Ship

Run only when the user explicitly invokes `ship`. Read the latest artifact on
the branch, then perform the next relevant steps yourself, in order, until a
gate below or the final checkpoint. Do not announce a plan and stop: if the step
is model-invokable, do it.

Plan Mode outranks this skill. While Plan Mode is active, run only read-only
steps and never write.

## Entering

| What exists now | Start at | Skip because |
| --- | --- | --- |
| A raw request with no clear outcome | `ideation` | - |
| Two or more options already named | `decide` | Do not generate more options. |
| A plan with open decisions | `grilling` | Stop for each round and for separate plan confirmation. |
| A closed decision without testable acceptance | `to-spec` | - |
| A spec without slices | `to-tickets` | - |
| A bug whose cause is unknown | `diagnose` | Do not design a fix first. |
| A ready slice or a small clear change | `tdd` or `implement` | No spec or ticket ritual for a one-file fix. |
| A diff that is ready for review | `verify`, then `review-diff` | Never implement it again. |
| A handoff from another session | `handoff-read` | Reconcile before doing anything else. |

`ideation`, `decide`, `grilling`, `to-spec`, `to-tickets`, `diagnose`, `tdd`,
`implement`, `verify`, `review-diff`, `make-pr-easy-to-review`, `deslop`,
`handoff-read` and `handoff-write` are model-invokable, so run them. Skills
marked manual-only stay manual: name them and stop for the owner.

## The loop

1. Verify before review: a diff without current check evidence goes to `verify`
   first.
2. Review the verified diff with `review-diff`. A regression or blocking
   finding goes back to `tdd` when test-first proof is needed, otherwise to
   `implement`, then `verify` again.
3. Release only within authorization. Prepare the push, activation, deploy or
   secret edit, print the exact command, and stop for the owner.
4. Close with `handoff-write`: what changed, the checks and their result, what
   is still open, and the one next action.

## Gates

Stop and say why at:

- **Scope** — the next step would change what was asked for.
- **Evidence** — a required check cannot run, or its result contradicts the
  claim.
- **Approval** — the step needs push, activation, deploy, a secret edit, a
  purchase, or another owner-only action. Name the gate and who can open it.
- **Checkpoint** — the work is done or the session is ending.

Manual-only hand-offs: `deliver` (release checklist), `retro` (outcome and
improvement), `finish-branch` (integration), `card-approve`/`card-import`
(learning cards). Name the exact command for the owner instead of running it.

Never weaken Plan Mode, SecretSpec, Tirith or project trust to get a step
through. A gate you cannot open is a result, not an obstacle to route around.
