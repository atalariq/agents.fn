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
| `modules/config/<harness>/` | adapter-specific instructions and settings |
| `modules/config/pi/extensions/` | Pi extensions that are not a package |
| `modules/config/pi/agents/` | subagent role definitions |
| `skills/` | the skill library |
| `scripts/link.sh` | links tracked config into `$HOME`; no runtime data |
| `scripts/check-skills.py` | skill frontmatter and policy validation |

Installed skill paths: `~/.agents/skills` (OpenCode, Codex) and
`~/.claude/skills` (Claude). Pi loads the library through `pi-multi-skills` or
`npx skills add atalariq/agents.fn`.

## Pi config and runtime

`modules/config/pi/` holds the tracked config: settings, the model router, the
package list, agents, extensions, prompts, snippets and themes.
`~/.pi/agent/` holds the same config files as links, plus runtime data that is
never tracked: `auth.json`, `mcp-auth.json`, `sessions/`, and plugin caches.

```sh
./scripts/link.sh --dry-run   # show which config files would be linked
./scripts/link.sh             # link them
./scripts/link.sh --undo      # remove only those links
```

Edit a tracked file in the checkout and restart Pi (or `/reload` for an
extension). Do not copy the whole directory: a directory link would make Pi
write sessions and auth into the repository.

## Checks

```sh
python3 scripts/check-skills.py
./scripts/check-public.sh
nix flake check --no-build
nix fmt -- --check flake.nix modules/config
```
