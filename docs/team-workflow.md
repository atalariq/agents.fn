# Team workflow — proposal (DOT-GTJF)

Status: direction decided 2026-12-16. No new tooling and nothing
mandatory: the skills adapt to the project they join. Solo work keeps
using `how-to.md` unchanged.

## What other tools do

Two reference workflows shaped this proposal:

- **OpenSpec** (Fission AI, TypeScript/npm): fluid, artifact-DAG workflow.
  A change lives in `openspec/changes/<name>/` as `proposal.md`,
  delta `specs/`, and `tasks.md`; finished changes archive into the
  long-lived spec tree. Strong on brownfield work because specs are deltas
  against an existing system. No automatic git branch; the folder is the
  contract, readable by any harness.
- **Spec Kit** (GitHub, Python): linear phases behind slash commands —
  constitution, then specify → plan → tasks → implement → converge, with
  optional clarify/checklist/analyze gates. Excellent for greenfield;
  heavier ceremony and a per-feature branch convention.

Sources: <https://github.com/Fission-AI/OpenSpec>,
<https://github.com/github/spec-kit>,
<https://hiddedesmet.com/speckit-vs-openspec>,
<https://hashrocket.com/blog/posts/openspec-vs-spec-kit-choosing-the-right-ai-driven-development-workflow-for-your-team>

## Proposal: borrow the artifact shape, keep our skills

Do not adopt either CLI. Take OpenSpec's folder shape as a plain-markdown
convention and map the phases onto skills this repo already has:

| Phase | Artifact | Existing skill |
| --- | --- | --- |
| Intake | aven task (or external ticket link) | `triage` |
| Proposal | `changes/<id>/proposal.md` — problem, options, decision | `propose`, `decide`, `grilling` |
| Spec | `changes/<id>/spec.md` — behavior, acceptance, non-goals | `to-spec`, `architect` (ADR when a boundary moves) |
| Plan | `changes/<id>/tasks.md` — slices, owners, write paths | `writing-plans`, `orchestrate` |
| Build | branch per change | `implement`, `tdd` |
| Verify | evidence in the PR or task note | `verify` |
| Review | PR review threads resolved against spec | `review-diff`, `make-pr-easy-to-review` |
| Close | archive delta into the spec tree, close ticket | `handoff-write`, `ship` |

The repo's `AGENTS.md` files plus `docs/reference.md` already play the
Spec Kit "constitution" role: standing rules every harness reads first.
No second constitution file.

## Contracts

- **Ownership.** One writer per file per change (`orchestrate` lanes). A
  change folder names its owner; reviewers do not edit the same slice they
  review.
- **Ticketing.** Aven is the local source of truth. An external ticket
  (Jira, GitHub Issues) is linked by ID in `proposal.md`, never copied
  wholesale; status changes on the external tracker are mirrored by note,
  not by automation, until a team actually needs sync.
- **PRs.** Every PR description links the task ID and wherever the
  project keeps its plan/spec (a `changes/<id>/` folder only when the
  project uses one), states acceptance evidence, and lists what was not
  checked. Review threads are resolved against that artifact, not
  against chat memory.
- **Handoffs.** Cross-tool handoff is the plan/spec artifact plus the
  task note (`handoff-write` format): state, evidence, next action,
  blockers. Chat context is never the only copy.
- **Multi-harness.** Artifacts are plain Markdown in the repo. Any agent
  harness (Pi, OpenCode, Claude Code) reads and writes the same folders;
  harness-specific instructions stay in `config/<harness>/`.

## Decision (2026-12-16)

No new tools. The skills adapt to the workflow already in the project:
its rules, tracker, and PR process win, and artifacts live where the
project already keeps them. In a new project with no established
workflow, these skills are the default workflow — plan/spec artifacts
in the repo (the shape above), evidence in the task and PR. A
`changes/<id>/` folder is one option for that default, not a mandate
to impose on a running project. Add templates or tooling only when a
real project repeats the same miss twice.
