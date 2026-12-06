---
name: ship
description: Find the next step from an incoming request to a verified, reviewed delivery.
disable-model-invocation: true
---

# Ship

Run only when the user explicitly invokes `ship`. Use the current artifact to
name one next skill and its exit condition, then stop for the user to invoke
it (`/skill:<name>` in Pi). If the skill is unavailable, report the gap. Check
installed skill files when in doubt; the visible list can omit manual skills.

| Current artifact or state | Next skill | Exit condition |
| --- | --- | --- |
| Raw request or bug report | `triage` | A brief records readiness and the next action or unblock step. |
| Triaged work that still needs a spec | `to-spec` | The spec records scope, acceptance criteria, and any decisions still open. |
| Buildable spec that needs splitting | `to-tickets` | Draft tickets cover the spec's acceptance checks and record dependencies. |
| Ready test-first slice | `tdd` | The test fails for the intended reason before the fix and passes after the final edit. |
| Other ready ticket or small change with clear acceptance criteria | `implement` | The scoped change and focused check results or gaps are reported. |
| Diff without current check evidence | `verify` | Each criterion has a result or an explicit verification gap. |
| Verified diff without a review | `review-diff` | Findings or a no-findings result are recorded against the reviewed diff. |
| Reviewed diff headed for a PR, without a reviewer brief | `make-pr-easy-to-review` | The brief explains the change, where to start, and how to verify it. |
| Verified, reviewed candidate that needs a release checklist | `deliver` | The owner has the checklist, exact commands where known, and any approval or evidence gaps. |
| Delivery outcome recorded | `retro` | The outcome, checks, and one improvement are recorded at a named location. |

Use evidence for the current diff. For a regression or blocking review
finding, choose `tdd` if the fix needs test-first proof; otherwise choose
`implement`. If required evidence or approval is blocked, report what would
unblock it and who can act. If only local `main` integration remains, point to
the repository's integration step after checks when permitted; do not perform
it. Local-only work skips the PR brief and release checklist unless requested.

At a session boundary, name `handoff-write` to save the artifact and open
step, or `handoff-read` to reconcile an incoming handoff with the checkout.
