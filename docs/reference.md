# Reference

Facts, not advice. For the reasoning, read [explanation.md](explanation.md).

## Skill groups

Skills live at `skills/<group>/<slug>/SKILL.md`, and the slug is what
`/skill:<name>` selects. The group is a reading aid; every harness still sees
the flat slug.

| Group | Skills |
|---|---|
| `discover` | `propose`, `decide`, `research`, `source-audit`, `adopt-skill`, `product-brief`, `triage` |
| `plan` | `grilling`, `pre-mortem`, `architect`, `writing-plans`, `review-plan`, `to-spec`, `orchestrate` |
| `deliver` | `implement`, `tdd`, `diagnose`, `deslop`, `design-ui`, `verify`, `review-diff`, `make-pr-easy-to-review` |
| `release` | `ship` |
| `handoff` | `handoff-read`, `handoff-write`, `retro` |
| `study` | `distill`, `card`, `card-approve` |
| `write` | `prose-edit`, `prose-id`, `technical-writing`, `to-wa`, `summarize`, `eli5`, `writing-skills` |

Use `grilling` for a branching request with open decisions. It can use
`propose`, `decide`, `pre-mortem`, or `architect` for a bounded question, then
return to the open decision. Use `writing-plans` after confirmation when a
plan is requested. For an authorized change, use `implement`, then `verify`
before `review-diff`. Use `handoff-write` when a handoff is needed;
closing a session does not itself grant permission to save one. `research`
and `source-audit` answer "what do the sources say" and "is this source
trustworthy"; neither is a code review.

`to-spec` is for a team or a change with several writers: it writes the
decision record and slices it into tickets. For
one builder, `writing-plans` is the plan.

### Manual-only skills

These carry `disable-model-invocation: true`, so only you can start them:

`ship`, `retro`, `card-approve`.

They are not installed for Antigravity, which has no way to hide them from the
model.

## `ship` routing

`ship` runs only when invoked. It reads the latest artifact and performs these
model-invokable steps itself, in order, stopping at the listed points.

| Artifact | Step | Stop when |
| --- | --- | --- |
| Raw request or bug report | `triage` | scope or readiness is unclear |
| Unclear outcome | `propose` | the request would widen |
| Named alternatives | `decide` | the owner must choose |
| Idea with open decisions | `grilling` | a round needs answers |
| Settled decisions | `writing-plans` | acceptance cannot be made testable |
| Team or multi-slice spec | `to-spec` | two tickets would write one file |
| Unknown cause | `diagnose` | the cause needs owner data |
| Ready plan | `tdd` or `implement` | the scope must change |
| Diff without evidence | `verify` | a check cannot run |
| Verified diff | `review-diff` | a blocker is found |
| Reviewed diff | `make-pr-easy-to-review` | the owner must push |
| End of a session | `handoff-write` | an owner action blocks |

Manual-only skills (`retro`, `card-approve`) are named, never run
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
| `scout` | `opencode-go/deepseek-v4.1-flash`, `low` | `read`, `grep`, `find`, `ls`, `web_search`, `fetch_content` |
| `reviewer` | `openai/gpt-6.2-sol`, `medium` | `read`, `grep`, `find`, `ls` |
| `implementer` (proposed diff) | `opencode-go/deepseek-v4.1-flash`, `high` | `read`, `grep`, `find`, `ls` |

Roles request isolation and no inherited transcript. The current runner can
resolve a model under another provider, and its options are not an OS sandbox.
Do not delegate writes with these roles. Check the exact provider and model
before launching a read-only role. See [approved work](approved-work.md).

The reviewer is deliberately on a different family from the builder. Context
isolation stops the reviewer from absorbing facts that only exist in the
conversation; family isolation stops it from sharing the builder's blind spots,
which a second pass on the same weights does not fix. `review-plan` and
`review-diff` both ask for that split and ask the reviewer to say which families
ran.

## Where things live

| Path | Contents |
| --- | --- |
| `config/agents/GLOBAL.md` | the shared rules; pasted whole into a harness |
| `config/<harness>/` | adapter-specific instructions and settings |
| `config/pi/extensions/` | Pi extensions that are not a package |
| `config/pi/agents/` | subagent role definitions |
| `skills/` | the skill library |
| `scripts/link.sh` | links tracked config into `$HOME`; no runtime data |
| `scripts/check-skills.py` | skill frontmatter, policy, and reference validation |
| `scripts/build-skill-bundles.py` | one uploadable zip per skill; refuses a cross-skill path |
| `scripts/run-proof.py` | runs a plan's Proof table and exits non-zero when a row fails |
| `scripts/audit-skills.py` | reports the shape of every skill: size, description, references, scripts, evals, gotchas |
| `scripts/eval-descriptions.py` | measures a description's trigger rate against its query set |

Installed skill paths: `~/.agents/skills` (OpenCode, Codex) and
`~/.claude/skills` (Claude). Pi discovers the installed library in
`~/.agents/skills`. The local multi-skills extension invokes skills Pi
has already loaded; it does not install or discover them.

## Pi config and runtime

`config/pi/` holds the tracked config: settings, the model router, the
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
nix flake check --no-build --all-systems --quiet
git ls-files -z -- flake.nix 'config/*.nix' | xargs -0 nix fmt --quiet -- --check
```
