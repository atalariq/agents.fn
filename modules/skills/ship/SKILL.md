---
name: ship
description: Find the next step from an incoming request to a verified, reviewed delivery.
disable-model-invocation: true
---

# Ship

On explicit invocation, use the current artifact (Aven item, spec, diff, check
output, or handoff) to name one next skill and its exit condition. Give the user
the command to invoke it (`/skill:<name>` in Pi) and stop. If the skill is
unavailable, report the gap. Check installed skill files when in doubt; the
model-visible list may omit user-invoked skills.

| Current artifact or state | Next skill | Exit condition |
| --- | --- | --- |
| Raw request or bug report | `triage` | The Aven item has a disposition and a next action. |
| Triaged work that still needs a spec | `to-spec` | The spec records scope, acceptance criteria, and any decisions still open. |
| Buildable spec that needs splitting | `to-tickets` | Aven has actionable tickets with acceptance criteria and dependencies. |
| Ready ticket or small change with clear acceptance criteria | `implement` (`tdd` for a test-first slice) | A diff addresses the acceptance criteria for the selected work. |
| Diff without current check evidence | `verify` | Applicable checks pass on this diff, with results recorded. |
| Verified diff without a review | `review-diff` | Findings are recorded and blocking findings are resolved. |
| Reviewed diff headed for a PR, without a reviewer brief | `make-pr-easy-to-review` | The brief explains the change, where to start, and how to verify it. |
| Verified, reviewed diff ready for delivery | `deliver` | Local `main` is updated after required checks when repo rules allow, and the handoff names the result and any owner-only action. |
| Delivery outcome recorded | `retro` | The outcome, checks, and one improvement are recorded at a named location. |

Use the latest valid evidence. A regression or blocking review finding sends
the work back to `implement` or `tdd`. An updated diff needs fresh `verify`
and `review-diff` evidence before `deliver`. If a required check is blocked by
the environment, report the blocker. A ready ticket can enter at `implement`;
local-only delivery skips the PR brief.

At a session boundary, recommend `handoff-write` when leaving work; the exit
is a saved handoff with the artifact and open step. Recommend `handoff-read`
when resuming; the exit is locating that artifact and identifying the open step.

If the next action needs an owner decision or extends the approved scope, state
what needs approval and stop. Push, activation, and deploy are owner-only;
hand back the exact command for the owner to run when known.
