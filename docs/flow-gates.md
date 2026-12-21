# Flow gates — design (DOT-H938)

Status: decided 2026-12-16 — convention first, no extension built.
Completion evidence lives in the existing skills (`verify` ties a pass
to the revision checked and treats a later affecting change as making
it stale; `ship` already refuses to carry proof across a changed
candidate). Revisit an enforcement extension only if work is repeatedly
marked ready or done without current test or review evidence. The
label contract and gates below are kept as the reference design for
that future option.

## Source idea

`gtheys/pi-my-rifle-ext` ships a pi-flow workflow: phases
(brainstorm → plan → implement → validate → feedback), aven ticket labels
as run state, a single tool allowed to write those labels, a landing gate
that blocks push/PR until review passes, and a retry cap per attempt.

## What we take, what we leave

Taken: labels-as-state, one writer for flow labels, a landing gate,
retry caps. Left behind, deliberately:

- The rifle distro itself: personally coupled (Jira/twg, SonarCloud
  tokens), tested on Pi 1.4.0, installs by mutating
  `~/.pi/agent/settings.json`. Our harness config is pinned in this repo.
- Bash literal-command interception and the fail-closed effect journal:
  high complexity for a solo-plus-small-team setup. Our subagent config
  already caps spawns (8 per run, 3 active children), which covers most
  of the retry-cap value with no new machinery.
- Herdr-pane subagents as a hard dependency.

Rejected alternative: adopt rifle pi-flow wholesale. Cost would be a
personal toolchain's maintenance surface inside a shared toolkit.

## Minimal design

Phases map onto skills that already exist; no new phase commands:

| Flow phase | Skill | Exit evidence |
| --- | --- | --- |
| plan | `writing-plans` / `to-spec` | plan or spec linked from the task |
| implement | `implement` / `tdd` | diff on the named branch |
| validate | `verify` | checks named in the task note with results |
| review | `review-diff` | findings recorded, blockers fixed or accepted |
| land | `ship` (manual, maintainer-started) | maintainer approval for push/publish |

Aven label contract (labels are the state, nothing else writes them):

- `flow/planned` — plan exists, work not started
- `flow/active` — implementation in flight
- `flow/review-passed` — validate + review evidence recorded on the task
- `flow/done` — landed; terminal, never reused

Gate rules, if built:

1. Only a dedicated `flow_transition` extension tool may add/remove
   `flow/*` labels. Direct `aven edit` label changes stay possible for
   the maintainer (no bash interception), but the tool refuses transitions
   whose evidence is missing: `review-passed` requires a verify result
   and a review note on the task; `done` requires `review-passed`.
2. Landing (`git push`, PR creation) is already maintainer-only through the
   `ship` skill. The gate adds one check there: refuse to prepare a push
   for a change whose task lacks `flow/review-passed`, unless the maintainer
   explicitly overrides in the same command.
3. Retry cap: reuse the existing subagent spawn caps; no per-attempt
   counter in v1.

## Decision (2026-12-16)

Start convention-only: evidence checklist in `verify`/`ship`, no
`flow_transition` extension, no mandatory aven labels, and no block on
opening a draft PR (a draft is where review happens). The `flow/*`
label names and gate rules above stay on record if repeated
premature-done cases ever justify building the extension.
