# Reference

Facts, not advice. For the reasoning, read [explanation.md](explanation.md).

## Skill groups

Skills live at `modules/skills/<group>/<slug>/SKILL.md`, and the slug is what
`/skill:<name>` selects. The group is a reading aid; every harness still sees
the flat slug. `modules/skills-archive/` holds retired skills and is not
installed.

| Group | Skills |
|---|---|
| `discover` | `ideation`, `decide`, `research`, `source-audit`, `triage` |
| `plan` | `grilling`, `pre-mortem`, `steelman`, `architect`, `writing-plans`, `review-plan`, `to-spec`, `to-tickets` |
| `build` | `implement`, `tdd`, `diagnose`, `deslop`, `verify`, `review-diff`, `make-pr-easy-to-review` |
| `release` | `ship`, `deliver`, `finish-branch` |
| `handoff` | `handoff-read`, `handoff-write`, `retro` |
| `study` | `learn`, `anki`, `placement`, `teach`, `quiz`, `teach-back`, `feynman`, `learning-evidence`, `spaced-review`, `card-candidate`, `card-formulate`, `card-approve`, `card-import` |
| `write` | `writing-skills` |

The default sequence is `ideation` or `decide`, then `grilling` and
`writing-plans`, then `implement` or `handoff-write`. `research` and
`source-audit` answer "what do the sources say" and "is this source
trustworthy"; neither is a code review.

### Manual-only skills

These carry `disable-model-invocation: true`, so only you can start them:

`ship`, `deliver`, `finish-branch`, `retro`, `learn`, `anki`, `card-approve`,
`card-import`, `steelman`.

They are not installed for Antigravity, which has no way to hide them from the
model.

## `ship` routing

`ship` runs only when invoked. It reads the latest artifact and performs these
model-invokable steps itself, in order, stopping at the listed gates.

| Artifact | Step | Stop when |
| --- | --- | --- |
| Raw request or bug report | `triage` | scope or readiness is unclear |
| Unclear outcome | `ideation` | the request would widen |
| Named alternatives | `decide` | the owner must choose |
| Plan with open decisions | `grilling` | a round needs answers or the final plan needs separate confirmation |
| Closed decision | `to-spec` | acceptance cannot be made testable |
| Buildable spec | `to-tickets` | two tickets would write one file |
| Unknown cause | `diagnose` | the cause needs owner data |
| Ready slice | `tdd` or `implement` | the scope must change |
| Diff without evidence | `verify` | a check cannot run |
| Verified diff | `review-diff` | a blocker is found |
| Reviewed diff | `make-pr-easy-to-review` | the owner must push |
| End of a session | `handoff-write` | an owner gate blocks |

Manual-only skills (`deliver`, `retro`, `finish-branch`, `card-approve`,
`card-import`) are named, never run by `ship`.

## Model routing (`atalariq/auto`)

The virtual model lives in `modules/config/pi/extensions/router.ts`; the rules
are pure functions in `router-policy.ts` and are covered by
`tests/pi-router-policy.test.ts`.

| Stage | Model | Effort |
| --- | --- | --- |
| Implementation, plan review, ordinary planning | `opencode-go/deepseek-v4.1-flash` | selected, capped at `medium` |
| Scout, helper, auxiliary/direct request | `opencode-go/deepseek-v4.1-flash` | `low` |
| Heavy plan or independent audit, explicit selection | `openai/gpt-6.2-sol` | `high` |
| Approved manual escalation for one build slice | `openai/gpt-6.2-sol` | `medium` unless explicitly increased |

Auto never dispatches frontier: the router cannot independently prove both
owner intent and the current read-only policy. A virtual `high` request stays
on DeepSeek at `medium` with a notice. If the exact cheap model is unavailable,
stop without selecting another provider. Select the exact frontier model by hand
and use a fresh DeepSeek build turn when leaving Plan. Do not infer quota from
Pi's model catalog or share credentials to measure usage.

### Subagent roles

| Agent | Model | Tools |
| --- | --- | --- |
| `scout` | `opencode-go/deepseek-v4.1-flash`, `low` | `read`, `grep`, `find`, `ls` |
| `reviewer` | `opencode-go/deepseek-v4.1-flash`, `medium` | `read`, `grep`, `find`, `ls` |
| `implementer` (proposed diff) | `opencode-go/deepseek-v4.1-flash`, `medium` | `read`, `grep`, `find`, `ls` |

Roles request isolation and no inherited transcript. The current runner can
resolve a model under another provider and its options are not an OS sandbox.
Do not delegate writes with these roles. Check the exact provider/model before
launching a read-only role; do not use unpinned built-ins in a frontier session.
See [approved work](approved-work.md).

## Where things live

| Path | Contents |
| --- | --- |
| `modules/config/agents/GLOBAL.md` | the shared rules; pasted whole into a harness |
| `modules/config/<harness>/` | adapter-specific instructions and settings snapshots |
| `modules/config/pi/extensions/` | the router and other Pi extensions |
| `modules/config/pi/agents/` | subagent role definitions |
| `modules/skills/` | the skill library |
| `scripts/snapshot.py` | the only writer between a runtime profile and its snapshot |
| `scripts/check-skills.py` | skill frontmatter and policy validation |

Installed skill paths: `~/.agents/skills` (OpenCode, Codex), `~/.claude/skills`
(Claude, when enabled), `~/.gemini/config/skills` (Antigravity, when enabled and
excluding the manual-only skills). Pi loads the library as a package.

## Checks

```sh
python3 scripts/check-skills.py
node --test tests/pi-router-policy.test.ts
./scripts/check-public.sh
nix flake check --no-build
nix fmt -- --check flake.nix modules lib
```
