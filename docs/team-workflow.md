# Team workflow — proposal (DOT-GTJF)

Status: proposal, not adopted. Owner decides before anything here is built
or made mandatory. Solo work keeps using `how-to.md` unchanged.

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
- **PRs.** Every PR description links the change folder and the task ID,
  states acceptance evidence, and lists what was not checked. Review
  threads are resolved against `spec.md`, not against chat memory.
- **Handoffs.** Cross-tool handoff is the change folder plus the task
  note (`handoff-write` format): state, evidence, next action, blockers.
  Chat context is never the only copy.
- **Multi-harness.** Artifacts are plain Markdown in the repo. Any agent
  harness (Pi, OpenCode, Claude Code) reads and writes the same folders;
  harness-specific instructions stay in `config/<harness>/`.

## Adoption steps if approved

1. Pilot on one real team change: create `changes/<id>/` by hand, no tooling.
2. After the pilot, decide whether a checklist or template is worth adding
   to `docs/`; resist a CLI until the manual shape hurts.
3. Add PR/issue templates only when a host repo repeats the same miss twice.

## Open decisions for the owner

1. Adopt the `changes/<id>/` convention at all, or keep plans in task notes?
2. If adopted: does the spec tree live in each project repo, or only in
   repos with more than one contributor?
3. Ticketing: stay aven-first with external links, or is there a team
   tracker that must become primary?
