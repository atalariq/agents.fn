# Reference

Facts, not advice. For the reasoning, read [explanation.md](explanation.md).

## Skill groups

Skills live at `skills/<group>/<slug>/SKILL.md`, and the slug is what
`/skill:<name>` selects. The group is a reading aid; every harness still sees
the flat slug. `modules/skills-archive/` holds retired skills and is not
installed.

| Group | Skills |
|---|---|
| `discover` | `ideation`, `decide`, `research`, `source-audit`, `triage` |
| `plan` | `grilling`, `pre-mortem`, `architect`, `writing-plans`, `review-plan`, `to-spec`, `to-tickets` |
| `deliver` | `implement`, `tdd`, `diagnose`, `deslop`, `verify`, `review-diff`, `make-pr-easy-to-review` |
| `release` | `ship` |
| `handoff` | `handoff-read`, `handoff-write`, `retro` |
| `study` | `learn`, `anki`, `placement`, `teach`, `quiz`, `teach-back`, `feynman`, `learning-evidence`, `spaced-review`, `card-candidate`, `card-formulate`, `card-approve`, `card-import` |
| `write` | `writing-skills`, `prose` |

The default sequence is `ideation` or `decide`, then `grilling` when a decision
is still open, then `writing-plans`, then `implement` and `verify`, then
`review-diff`. `handoff-write` closes a session that stops early. `research` and
`source-audit` answer "what do the sources say" and "is this source
trustworthy"; neither is a code review.

`to-spec` and `to-tickets` are for a team or a change with several writers. For
one builder, `writing-plans` is the plan.

### Manual-only skills

These carry `disable-model-invocation: true`, so only you can start them:

`ship`, `retro`, `learn`, `anki`, `card-approve`, `card-import`.

They are not installed for Antigravity, which has no way to hide them from the
model.

## `ship` routing

`ship` runs only when invoked. It reads the latest artifact and performs these
model-invokable steps itself, in order, stopping at the listed points.

| Artifact | Step | Stop when |
| --- | --- | --- |
| Raw request or bug report | `triage` | scope or readiness is unclear |
| Unclear outcome | `ideation` | the request would widen |
| Named alternatives | `decide` | the owner must choose |
| Idea with open decisions | `grilling` | a round needs answers |
| Settled decisions | `writing-plans` | acceptance cannot be made testable |
| Team or multi-slice spec | `to-spec`, then `to-tickets` | two tickets would write one file |
| Unknown cause | `diagnose` | the cause needs owner data |
| Ready plan | `tdd` or `implement` | the scope must change |
| Diff without evidence | `verify` | a check cannot run |
| Verified diff | `review-diff` | a blocker is found |
| Reviewed diff | `make-pr-easy-to-review` | the owner must push |
| End of a session | `handoff-write` | an owner action blocks |

Manual-only skills (`retro`, `card-approve`, `card-import`) are named, never run
by `ship`.

## Model routing

Pi starts with Bifrost's `bifrost/auto`, which routes to
`opencode-go/deepseek-v4.1-flash`. The builder starts at `high` effort. If the
proof still fails after a review, raise the same model to `max` before changing
models. Select `openai/gpt-6.2-sol` by hand for a heavy plan or an independent
review, starting at `medium` and raising to `high` only when the cheaper pass
misses something.

OpenCode Go lists `low`, `high`, and `max` for DeepSeek V4.1 Flash. The
provider maps `medium` and `xhigh` to `high`, so those two levels are not extra
steps on this model.

| Stage | Model | Effort |
| --- | --- | --- |
| Implementation, ordinary planning | `opencode-go/deepseek-v4.1-flash` | `high`, then `max` |
| Scout, helper, auxiliary request | `opencode-go/deepseek-v4.1-flash` | `low` |
| Heavy plan or independent audit | `openai/gpt-6.2-sol` | `medium`, then `high` |

Do not infer quota from Pi's model catalog or share credentials to measure
usage.

### Subagent roles

| Agent | Model | Tools |
| --- | --- | --- |
| `scout` | `opencode-go/deepseek-v4.1-flash`, `low` | `read`, `grep`, `find`, `ls` |
| `reviewer` | `opencode-go/deepseek-v4.1-flash`, `high` | `read`, `grep`, `find`, `ls` |
| `implementer` (proposed diff) | `opencode-go/deepseek-v4.1-flash`, `high` | `read`, `grep`, `find`, `ls` |

Roles request isolation and no inherited transcript. The current runner can
resolve a model under another provider, and its options are not an OS sandbox.
Do not delegate writes with these roles. Check the exact provider and model
before launching a read-only role. See [approved work](approved-work.md).

## Where things live

| Path | Contents |
| --- | --- |
| `modules/config/agents/GLOBAL.md` | the shared rules; pasted whole into a harness |
| `modules/config/<harness>/` | adapter-specific instructions and settings snapshots |
| `modules/config/pi/extensions/` | Pi extensions that are not a package |
| `modules/config/pi/agents/` | subagent role definitions |
| `skills/` | the skill library |
| `scripts/snapshot.py` | the only writer between a runtime profile and its snapshot |
| `scripts/check-skills.py` | skill frontmatter and policy validation |

Installed skill paths: `~/.agents/skills` (OpenCode, Codex), `~/.claude/skills`
(Claude, when enabled), `~/.gemini/config/skills` (Antigravity, when enabled and
excluding the manual-only skills). Pi loads the library as a package.

## Pi sync

`agents.nix` holds the pinned package list, the shared settings, and the
skills. `~/.pi/agent` holds local preferences, logins, and sessions. The
snapshot tool moves only the managed keys between them:

```sh
python3 scripts/snapshot.py status          # see which files differ
python3 scripts/snapshot.py diff pi         # see the exact change
python3 scripts/snapshot.py push pi         # apply repo -> runtime, with a backup
python3 scripts/snapshot.py push pi --force # apply after reviewing a known drift
python3 scripts/snapshot.py pull pi --write    # copy runtime -> repo for review
```

`pull` replaces the old `capture` name; `capture` still works and prints a
deprecation notice.

`agents-snapshot` is the same script when the Home Manager wrapper is
installed. `push` refuses a runtime that changed since the last capture; use
`--force` only after reading the diff and accepting the local loss. `capture`
writes only the keys listed for that file, strips local package paths, and runs
the secret scan before any write. `merge` is the interactive per-key choice.
Review the Git diff before committing an export. Never copy the whole profile:
logins, sessions, caches, and local paths stay out.

## Checks

```sh
python3 scripts/check-skills.py
./scripts/check-public.sh
nix flake check --no-build
nix fmt -- --check flake.nix modules lib
```
