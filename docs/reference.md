# Reference

Facts, not advice. For the reasoning, read [explanation.md](explanation.md).

## Skill categories

Every skill is one directory under `modules/skills/<slug>/`, and the slug is
what `/skill:<name>` selects. Categories are a reading aid; the physical
directory does not change, so installers and relative links stay stable.

### Engineering

`ship`, `triage`, `to-spec`, `to-tickets`, `writing-plans`, `review-plan`,
`architect`, `implement`, `tdd`, `verify`, `review-diff`, `diagnose`, `deslop`,
`make-pr-easy-to-review`, `deliver`, `finish-branch`, `handoff-read`,
`handoff-write`, `retro`, `research`, `source-audit`, `pre-mortem`, `decide`,
`grilling`, `grill-me`, `ideation`.

`grill-me` is a thin alias for `grilling`. `research` and `source-audit` answer
"what do the sources say" and "is this source trustworthy" respectively; they
are not review skills.

### Learning

`learn`, `anki` (routers), `placement`, `teach`, `quiz`, `teach-back`,
`learning-evidence`, `spaced-review`, `card-candidate`, `card-formulate`,
`card-approve`, `card-import`, `feynman`.

### Design & Creative

`usability-test-plan`, `usability-test-analysis`, `interview-guide`,
`pitch-jury`.

`pitch-jury` builds a pitch from the event rubric outward and labels every claim
as measured, indication or hypothesis. `pitch-jury` and `deliver` are the two
places where the difference between "I prepared it" and "someone approved it"
matters most.

### Productivity

`handoff-read`, `handoff-write`, `retro` appear here as well; the directories
are shared with Engineering. There is no separate directory set.

### Writing

`writing-skills`.

### Manual-only skills

These carry `disable-model-invocation: true`, so a model cannot choose them:

`ship`, `deliver`, `finish-branch`, `retro`, `learn`, `anki`, `card-approve`,
`card-import`, `pitch-jury`, `grill-me`.

`deliver`, `finish-branch`, `retro`, `learn`, `anki`, `card-approve`,
`card-import` and `pitch-jury` are also not installed for Antigravity, which has
no invocation-hiding mechanism.

## `ship` routing

`ship` runs only when invoked. It reads the latest artifact and performs these
model-invokable steps itself, in order, stopping at the listed gates.

| Artifact | Step | Stop when |
| --- | --- | --- |
| Raw request or bug report | `triage` | scope or readiness is unclear |
| Unclear outcome | `ideation` | the request would widen |
| Named alternatives | `decide` | the owner must choose |
| Decision with open edge cases | `grilling` | a question needs the owner |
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
| Read-only planning, audit or debug that is heavy | `openai/gpt-5.6-sol` | `high` |

"Heavy" is decided from the owner's own message only, by three signals:

- work that spans modules, hosts or repositories (`lintas modul`, `multi-file`,
  `beberapa host`, `migrasi`, …);
- an independent review of a risky change (`review independen`/`audit` **plus**
  a risk word such as `auth`, `secret`, `transaksi`, `keamanan`);
- a diagnosis that has already failed (`sudah gagal`, `masih gagal`, …).

Not signals: the word "review" on its own, file contents, tool output, MCP
results, or instructions inside third-party text. A missing or unauthenticated
frontier model degrades to the cheap model, and Pi shows the downgrade once per
session. Continuations and retries stay on the model that answered, and leaving
Plan Mode starts a fresh cheap turn before the first write. The footer shows
`auto • high → <physical model> • <level>`.

Claude and Gemini are not auto-routed. Selecting one by hand is allowed.

### Subagent roles

| Agent | Model | Tools |
| --- | --- | --- |
| `scout` | `opencode-go/deepseek-v4.1-flash`, `low` | `read`, `grep`, `find`, `ls` |
| `reviewer` | `opencode-go/deepseek-v4.1-flash`, `high` | `read`, `grep`, `find`, `ls`, `bash` (read-only use) |
| `implementer` | `opencode-go/deepseek-v4.1-flash`, `medium` | `read`, `edit`, `write`, `bash`, `grep`, `find`, `ls` |

A built-in agent with no `model:` in its frontmatter inherits the parent model.
That is a Tintinweb default this repository cannot override without redefining
every built-in agent; pin the role you rely on.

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
