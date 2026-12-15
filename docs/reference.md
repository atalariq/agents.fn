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
| `handoff` | `handoff-read`, `handoff-write`, `retro`, `standup` |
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

`ship` runs only when invoked. It resumes at the first unfinished step for the
approved artifact, carries forward evidence that still applies, and performs
the remaining model-invokable steps without asking the owner to route them.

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
| Diff without current evidence | `verify` | required proof cannot be obtained |
| Verified diff without a current passing review | `review-diff` | required review cannot run or a material finding remains after correction |
| Verified and reviewed candidate | Prepare the release, or hand off if prep is out of scope or already done | publication or a history rewrite needs separate approval |
| End of a session | `handoff-write` (chat only if read-only or saving is not authorized) | an owner action blocks |

Manual-only skills (`retro`, `card-approve`) are named, never run
by `ship`. Starting it does not grant new permission to delegate, change
model routes, spend, or publish.

### Upstream ideas adopted

These are local rules, not imported workflows or dependencies:

- [Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model):
  the reader's restatement in `review-plan`, and handing the approved artifact
  to a reviewer without the builder's conversation.
- [Supermatt](https://github.com/svyatov/supermatt): adjacent runtime coverage in
  `verify` and upstream-first dependency provenance in `implement`.
- [Compound Engineering](https://github.com/everyinc/compound-engineering-plugin):
  evidence checks before a review verdict, a runnable prototype for an open
  interaction decision, independently developed architecture options when a
  sketch cannot settle an expensive choice, and a recurrence test in `retro`.

Repository-wide design drift audits, a managed glossary, and model-retuning
benchmarks are deferred. They are separate jobs, not extra routing steps.

## Model routing

Pi uses explicit models per role on the ThinkPad; there is no automatic routing
extension. The main session selects its model directly. Scout, researcher, and
tester use DeepSeek V4.1 Flash at low effort; implementer uses
`openai/gpt-6.2-sol` at high effort; reviewer uses `openai/gpt-6.3-astra` at
medium effort so it is independent from the builder. These are
`subagents.agentOverrides`; the standalone profile strips them and inherits the
user's selected model. A missing model fails the role without fallback.

### Subagent roles

| Agent | Job | Main tools |
| --- | --- | --- |
| `scout` | Read-only repository map, callers, impact | reads, Lens navigation, CodeGraph MCP |
| `researcher` | External API and upstream checks | Context7 MCP, web research |
| `implementer` | Approved changes in its own worktree | writes, shell, Lens, CodeGraph, Context7 |
| `reviewer` | Independent review; may call researcher | read-only Lens and CodeGraph, researcher |
| `tester` | Runs checks and reports evidence; no source edits | shell and read-only analysis |

The limits start at 3 active children, 8 spawns per run, and 24 per session.
Reviewer is the only nested caller and may call researcher only. Tool allowlists
are not an OS sandbox; use them on trusted projects and approved briefs.

## Where things live

| Path | Contents |
| --- | --- |
| `config/agents/GLOBAL.md` | the shared rules; copied or linked as harness instructions |
| `config/<harness>/` | adapter-specific instructions and settings |
| `config/pi/extensions/` | Pi extensions that are not a package |
| `config/pi/agents/` | native subagent role definitions |
| `skills/` | the skill library |
| `packages/` | pinned official Linux binaries and the standalone Pi launcher |
| `scripts/export-workflow.sh` | non-Nix archive of config and skills |
| `scripts/check-skills.py` | skill frontmatter, policy, and reference validation |
| `scripts/build-skill-bundles.py` | one uploadable zip per skill; refuses a cross-skill path |
| `scripts/run-proof.py` | runs a plan's Proof table and exits non-zero when a row fails |
| `scripts/audit-skills.py` | reports the shape of every skill: size, description, references, scripts, evals, gotchas |
| `scripts/eval-descriptions.py` | measures a description's trigger rate against its query set |

Installed skill paths: `~/.agents/skills` (OpenCode, Codex). Pi discovers the
same library and the standalone launcher supplies the packaged copy explicitly.

## Pi config and runtime

`config/pi/` holds the tracked config: settings, package list, five role
definitions, extensions, prompts, snippets, themes, MCP config, and the Starline
footer. `~/.pi/agent/` holds ThinkPad links to those files plus runtime data that
is never tracked: `auth.json`, `mcp-auth.json`, `sessions/`, and plugin caches.
The ThinkPad accepts direct edits through Pi; review those changes as tracked
working diffs.

`nix run .#pi` uses a separate standalone profile at
`${XDG_STATE_HOME:-~/.local/state}/pi/standalone/agent`. It copies missing
defaults once, leaves existing files alone, and never copies auth, sessions, or
trust from `~/.pi/agent`. `--agent-dir` and `PI_CODING_AGENT_DIR` remain explicit
overrides. `nix run .#pi-runtime` is the raw binary for a normal profile.

## Checks

```sh
python3 scripts/check-skills.py
./scripts/check-public.sh
nix flake check --no-build --all-systems --quiet
git ls-files -z -- flake.nix 'config/*.nix' | xargs -0 nix fmt --quiet -- --check
```
