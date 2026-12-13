---
name: ship
description: Carry a request to a verified, reviewed delivery by running the model-invokable steps the current artifact needs.
disable-model-invocation: true
---

# Ship

Run only when the user explicitly invokes `ship`. Read the latest artifact on
the branch, then perform the next relevant steps yourself, in order, until a
stop below or the final checkpoint. Do not announce a plan and stop: if the
step is model-invokable, do it.

## Entering

| What exists now | Start at | Skip because |
| --- | --- | --- |
| A raw request or bug report | `triage` | Scope or readiness is unclear. |
| An idea the owner has already decided to build | `propose` | Argue before agreeing, not after. |
| Two or more options already named | `decide` | Do not generate more options. |
| An idea with open decisions | `grilling` | Stop for each round. |
| Settled decisions without a plan | `writing-plans` | One plan, not a spec ritual. |
| A plan that needs a team or several slices | `to-spec` | Only for multiple writers. |
| A bug whose cause is unknown | `diagnose` | Do not design a fix first. |
| A ready plan or a small clear change | `tdd` or `implement` | No plan ritual for a one-file fix. |
| A diff that is ready for review | `verify`, then `review-diff` | Never implement it again. |
| Tickets that several writers must run | `orchestrate` | Assignment, isolation and merge; not another plan. |
| A handoff from another session | `handoff-read` | Reconcile before doing anything else. |

`triage`, `propose`, `decide`, `grilling`, `writing-plans`, `to-spec`,
`diagnose`, `tdd`, `implement`, `verify`, `review-diff`,
`make-pr-easy-to-review`, `deslop`, `handoff-read`, and `handoff-write` are
model-invokable, so run them. Manual-only skills stay manual: name them and
stop for the owner.

Match the entry to the size. A one-file fix goes straight to `implement`; one
writer with several files gets `writing-plans`; several writers or slices get
`to-spec`. Under a deadline, shorten the plan and keep the proof.

## The loop

1. **Prove before review.** A diff without current check evidence goes to
   `verify` first. Run the plan's proof through the real entry point.
Unless the work moved after the review, a reviewed integration candidate carries
its evidence forward. Re-running the same proof on the same revision is a
check that cannot fail, which is not proof.

2. **Review the verified diff.** Use `review-diff`. A regression or blocking
   finding goes back to `tdd` when test-first proof is needed, otherwise to
   `implement`, then `verify` again.
3. **Prepare the release.** Name the candidate and base revision, the evidence
   tied to each acceptance criterion, the artifacts, and the rollback trigger,
   known-good version, and recovery check. Print the exact owner commands. Do
   not run push, activation, deploy, secret edits, or other owner actions.
4. **Close with a handoff.** Use `handoff-write`: what changed, the checks and
   their result, what is still open, and the one next action.

## Stops

Stop and say why at:

- **Scope.** The next step would change what was asked for.
- **Evidence.** A required check cannot run, or its result contradicts the
  claim.
- **Approval.** The step needs push, activation, deploy, a secret edit, a
  purchase, or another owner-only action. Name the stop and who can clear it.
- **Checkpoint.** The work is done or the session is ending.

Manual-only hand-offs: `retro` (outcome and improvement), `card-approve`
(learning cards). Name the exact command for the owner instead of running it.

Never weaken SecretSpec, Tirith, or project trust to get a step through. A stop
you cannot clear is a result, not an obstacle to route around.
