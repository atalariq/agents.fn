# Reference

Facts, not advice. For choosing a path, read [how-to.md](how-to.md). For the Pi
loadout, read [pi-loadout.md](pi-loadout.md).

## Skill groups

Skills live at `skills/<group>/<slug>/SKILL.md`; the slug is what
`/skill:<name>` selects. The group is a reading aid; every harness sees the flat
slug.

Skills here are a set, not a shelf of independent plugins. Some skills hand off
to or name sibling skills, share this repository's workflow rules, or ship as a
package. A single-skill ZIP from `scripts/build-skill-bundles.py` only works
where it does not rely on a sibling; check its references before copying one
out.

| Group | Skills |
|---|---|
| `design` | `design-ui`, `ux-design` |
| `engineering` | `implement`, `tdd`, `diagnose`, `deslop`, `verify`, `review-diff`, `make-pr-easy-to-review` |
| `product` | `product-brief`, `product-discovery` |
| `research` | `research`, `source-audit`, `adopt-skill`, `benchmark-models` |
| `study` | `distill`, `card`, `card-approve` |
| `workflow` | `propose`, `decide`, `grilling`, `triage`, `pre-mortem`, `architect`, `writing-plans`, `review-plan`, `to-spec`, `orchestrate`, `herdr-core`, `ship`, `handoff-read`, `handoff-write`, `retro`, `standup` |
| `writing` | `prose-edit`, `prose-id`, `technical-writing`, `to-wa`, `summarize`, `eli5`, `writing-skills` |

### Manual-only skills

These carry `disable-model-invocation: true`, so only you can start them:
`ship`, `retro`, `card-approve`. They are not installed for Antigravity, which
has no way to hide them from the model.

## `ship` routing

`ship` runs only when invoked. It resumes at the first unfinished step for the
approved artifact, carries forward evidence that still applies, and performs
the remaining model-invocable steps without asking the maintainer to route them.

| Artifact | Step | Stop when |
| --- | --- | --- |
| Raw request or bug report | `triage` | scope or readiness is unclear |
| Unclear outcome | `propose` | the request would widen |
| Named alternatives | `decide` | the maintainer must choose |
| Idea with open decisions | `grilling` | a round needs answers |
| Settled decisions | `writing-plans` | acceptance cannot be made testable |
| Team or multi-slice spec | `to-spec` | two tickets would write one file |
| Unknown cause | `diagnose` | the cause needs data only the maintainer has |
| Ready plan | `tdd` or `implement` | the scope must change |
| Diff without current evidence | `verify` | required proof cannot be obtained |
| Verified diff without a current passing review | `review-diff` | required review cannot run or a material finding remains after correction |
| Verified and reviewed candidate | Prepare the release, or hand off if prep is out of scope or already done | publication or a history rewrite needs separate approval |
| End of a session | `handoff-write` (chat only if read-only or saving is not authorized) | a maintainer action blocks |

Manual-only skills (`retro`, `card-approve`) are named, never run by `ship`.
Starting it does not grant new permission to delegate, change model routes,
spend, or publish.

## Model routing

The main session default is the virtual `router/auto` model
(`defaultProvider: router`, `defaultModel: auto`). Profiles are selected with
`/model router/auto` (default, opencode-go 1M-context lane) or `/model
router/openai` (explicit OpenAI 272K-context lane; config:
`config/pi/extensions/model-router/config.json`). In `router/auto`:

| Phase | Chain (candidate groups; `/` interchangeable, `>` fallback) |
| --- | --- |
| `quick` | `deepseek-v4.1-flash:low` |
| `plan` | `muse-ember-1.1:high > deepseek-v4.1-flash:high` |
| `implement` | `deepseek-v4.1-flash:high` |
| `review` | `muse-ember-1.1:high > deepseek-v4.1-flash:max` |
| `heavy` | `deepseek-v4.1-flash:max` |

The explicit `openai` preset keeps the whole 272K-context family:
`gpt-6.1-terra:medium` for quick/implement and terra:high for plan/review/heavy,
with sol medium/high and astra high as fallbacks (never sol low).

A user turn goes to a classifier model when one is authenticated (Jev via
`opencode-go/jev-1.14` first, then other classifiers), falling back to keyword
and threshold heuristics. `heavy` covers high-trust work such as agent skills,
agent rules, security, credentials, secrets, and trust. `direct` requests
(compaction summaries, extension calls) use the `quick` tier. Thinking is
per-candidate; the selected virtual thinking level is a ceiling. While a
virtual profile is active, a widget above the editor shows the physical
model, thinking level, and phase of the most recent routed request.

Role overrides (`subagents.agentOverrides`): `scout`, `researcher`, and `tester`
run `opencode-go/deepseek-v4.1-flash` at low; `implementer` runs the same model
at high; `reviewer` runs `opencode-go/muse-ember-1.1` at high. OpenAI models
stay behind explicit selection or the `router/openai` preset. The standalone
profile strips overrides; a missing model fails the role without fallback.

### Subagent roles

| Agent | Job | Main tools |
| --- | --- | --- |
| `scout` | Read-only repository map, callers, impact | reads, Lens navigation, CodeGraph MCP |
| `researcher` | External API and upstream checks | web search/fetch, source checks |
| `implementer` | Approved changes in its own worktree | writes, shell, Lens, CodeGraph, Context7 |
| `reviewer` | Independent review; may call researcher | read-only Lens and CodeGraph, researcher |
| `tester` | Runs checks and reports evidence; no source edits | shell and read-only analysis |

Limits: 3 active children, 8 spawns per run, 24 per session. Reviewer is the
only nested caller and may call researcher only. Tool allowlists are not an OS
sandbox; use them on trusted projects and approved briefs.

## Where things live

| Path | Contents |
| --- | --- |
| `config/agents/GLOBAL.md` | shared rules; copied or linked as harness instructions |
| `config/<harness>/` | adapter-specific instructions and settings |
| `config/pi/extensions/` | local Pi extensions (model router, aven-context, notify, title, rtk, multi-skills, ssh-host) |
| `config/pi/agents/` | native subagent role definitions |
| `config/pi/prompts/` | Pi prompt templates (`implement-fresh`) |
| `skills/` | the skill library |
| `docs/` | this guide, the reference, and the Pi loadout |
| `packages/` | pinned official Linux binaries and the standalone Pi launcher |
| `bench/` | sanitized probe corpus, benchmark helpers, and pinned render shell |
| `scripts/export-workflow.sh` | non-Nix archive of config and skills |
| `scripts/model-bench.py` | runs the fixed model benchmark and writes dated reports |
| `scripts/check-skills.py` | skill frontmatter, policy, and reference validation |
| `scripts/build-skill-bundles.py` | one uploadable zip per skill |
| `scripts/run-proof.py` | runs a plan's Proof table |
| `scripts/audit-skills.py`, `scripts/eval-descriptions.py` | skill shape and description reports |

Installed skill paths: `~/.agents/skills` (OpenCode, Codex). Pi discovers the
same library; the standalone launcher supplies the packaged copy explicitly.

## Pi config and runtime

`config/pi/` holds the tracked config: settings, packages, role definitions,
local extensions, prompts, MCP adapter config, and the two extension configs
(`hermes-memory-config.json`, `intercom/config.json`). `~/.pi/agent/`
holds ThinkPad links to those files plus untracked runtime data (`auth.json`,
`mcp-auth.json`, sessions, caches). Direct edits through Pi are tracked diffs.

`nix run .#pi` uses a standalone profile at
`${XDG_STATE_HOME:-~/.local/state}/pi/standalone/agent`. It copies missing
defaults once, leaves existing files alone, and never copies auth, sessions, or
trust from `~/.pi/agent`. `--agent-dir` and `PI_CODING_AGENT_DIR` remain explicit
overrides.

## Checks

```sh
python3 scripts/check-skills.py
./scripts/check-public.sh
just test
node --test tests/model-router.test.mjs tests/aven-context.test.mjs
nix flake check --no-build --all-systems --quiet
git ls-files -z -- flake.nix 'config/*.nix' | xargs -0 nix fmt --quiet -- --check
```
