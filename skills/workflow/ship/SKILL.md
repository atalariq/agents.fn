---
name: ship
description: Carry a request to a verified, reviewed delivery by running the model-invocable steps the current artifact needs.
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
disable-model-invocation: true
---

# Ship

Run only when the user explicitly invokes `ship`. Read the latest in-scope
artifact that matches the approved goal, checkout, and starting revision. Use
it to enter at the first unfinished step. Run each relevant step yourself
within the approved brief; do not ask the maintainer to choose the next skill or
repeat a decision already on record. A draft is not approval to implement.

## Entering

| What exists now | Start at | Skip because |
| --- | --- | --- |
| A raw request or bug report | `triage` | Scope or readiness is unclear. |
| An unchecked idea without approved scope | `propose` | Challenge it before building. |
| Two or more options already named | `decide` | Do not generate more options. |
| An idea with open decisions | `grilling` | Stop for each round. |
| Settled decisions without a plan | `writing-plans` | One plan, not a spec ritual. |
| A plan that needs a team or several slices | `to-spec` | Only for multiple writers. |
| A bug whose cause is unknown | `diagnose` | Do not design a fix first. |
| A ready plan or a small clear change | `tdd` or `implement` | No plan ritual for a one-file fix. |
| A diff without current proof | `verify` | Do not reimplement a finished diff. |
| A diff with current proof but without a current passing review | `review-diff` | Do not repeat checks on an unchanged candidate. |
| A candidate with current proof and a passing review | Prepare the release, or go straight to handoff if release prep is out of scope or already done. | Do not repeat checks or review on an unchanged candidate. |
| Tickets that several writers must run | `orchestrate` | Assignment, isolation and merge; not another plan. |
| A handoff from another session | `handoff-read` | Reconcile before doing anything else. |

`triage`, `propose`, `decide`, `grilling`, `writing-plans`, `to-spec`,
`diagnose`, `tdd`, `implement`, `verify`, `review-diff`,
`make-pr-easy-to-review`, `deslop`, `handoff-read`, and `handoff-write` are
model-invocable, so run them. Manual-only skills stay manual: name them and
stop for the maintainer.

Match the entry to the size. A one-file fix goes straight to `implement`; one
writer with several files gets `writing-plans`; several writers or slices get
`to-spec`. Under a deadline, shorten the plan and keep the proof.

## The loop

1. **Prove before review.** A diff without current check evidence goes to
   `verify` first. Run the plan's proof through the real entry point.
   Carry proof forward only where the candidate and the inputs that affect the
   check still match. Rerun checks affected by a change, not every check by
   default.
2. **Review the verified diff.** Skip `review-diff` only if the recorded review
   covers this exact base, candidate, and scope, includes any required independent
   assessment, and leaves no material finding open. Otherwise run or complete the
   missing review. When fixes are authorized, resolve a supported blocker within
   the approved scope using `tdd` or `implement`, then verify and review the
   affected change. For a read-only invocation, report the blocker without
   editing. If the same material finding persists after one correction or a
   required review is missing, stop and name what would unblock it. Do not treat
   an unresolved finding as cleared or repeat an unchanged review.
3. **Prepare the release.** For a branch or PR that needs reviewer notes, use
   `make-pr-easy-to-review` without rewriting history. Name the candidate and
   base revision, the evidence tied to each acceptance criterion, the artifacts,
   and the rollback trigger, known-good version, and recovery check. Print the
   exact maintainer commands. Do not run push, activation, deploy, secret edits, or
   other maintainer actions.
4. **Close with a handoff.** Use `handoff-write` for what changed, the checks
   and their result, what is still open, and the one next action. Return it in
   chat for a read-only invocation or when saving is not authorized. An
   existing handoff destination is not permission to write to it.

## Stops

Stop and say why at:

- **Scope.** The next step would change the approved goal, acceptance, or write
  paths, or the starting revision or another writer's work no longer matches.
- **Evidence.** Required proof or review is missing, or a material issue remains
  after the in-scope correction. A fixable failure goes back through the loop.
- **Approval.** An unresolved maintainer decision or new permission is needed.
  Invoking `ship` does not authorize delegation, a new model route, spending,
  push, activation, deployment, secret edits, or another maintainer-only action.
- **Checkpoint.** The work is done or the session is ending. State the single
  next maintainer action, if there is one; do not queue additional work by default.

Manual-only hand-offs: `retro` (outcome and improvement), `card-approve`
(learning cards). Name the exact command for the maintainer instead of running it.

Never weaken SecretSpec or project trust to get a step through. A stop
you cannot clear is a result, not an obstacle to route around.

## Gotchas

- Do not rerun an unchanged candidate's proof or review; carry evidence forward
  only when the candidate and inputs still match.
- Invoking `ship` is not approval for push, deploy, secret edits, spending, or
  another maintainer-only action.
- Manual-only skills stay manual; name the command instead of running it.
