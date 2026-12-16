# Flow gates — design (DOT-H938)

Status: design only. Building the enforcement extension needs owner
confirmation (see open decisions). Nothing here changes current behavior.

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
| land | `ship` (manual, owner-started) | owner approval for push/publish |

Aven label contract (labels are the state, nothing else writes them):

- `flow/planned` — plan exists, work not started
- `flow/active` — implementation in flight
- `flow/review-passed` — validate + review evidence recorded on the task
- `flow/done` — landed; terminal, never reused

Gate rules, if built:

1. Only a dedicated `flow_transition` extension tool may add/remove
   `flow/*` labels. Direct `aven edit` label changes stay possible for
   the owner (no bash interception), but the tool refuses transitions
   whose evidence is missing: `review-passed` requires a verify result
   and a review note on the task; `done` requires `review-passed`.
2. Landing (`git push`, PR creation) is already owner-only through the
   `ship` skill. The gate adds one check there: refuse to prepare a push
   for a change whose task lacks `flow/review-passed`, unless the owner
   explicitly overrides in the same command.
3. Retry cap: reuse the existing subagent spawn caps; no per-attempt
   counter in v1.

## Open decisions for the owner

1. Build the `flow_transition` extension, or start convention-only
   (labels by hand, gate = review checklist item)?
2. Label names as above (`flow/*`), or plain `planned/active/...`?
3. Gate only the `done` transition, or also block push/PR preparation
   like rifle's `flow_land`?
