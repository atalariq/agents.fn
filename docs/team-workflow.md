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

## Artifact shape (an option for a new project)

Do not adopt either CLI. When a new project has no workflow of its own, one
shared page is enough: outcome, one owner, acceptance, non-goals. Take
OpenSpec's folder shape as a plain-markdown convention only when a change grows
past a page; it is never imposed on a project you join. The phase-to-skill
mapping below is available either way:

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

- **Ownership.** One writer per file per change (`orchestrate` lanes). The
  plan or change artifact names its owner; reviewers do not edit the same
  slice they review.
- **Ticketing.** The project's tracker is the source of truth — its Jira,
  GitHub Issues, rubric, or task tool wins. Aven is used when the project uses
  it. Link external tickets by ID instead of copying them wholesale; mirror
  status by note, not automation, until a team actually needs sync.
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

## How large organizations run this (research note, 2026-12-16)

The same skeleton shows up at every scale; only the ceremony changes.

- **Small autonomous unit owns one outcome.** Amazon caps teams at
  two-pizza size (<10) to cut communication lines. Spotify squads are
  mini-startups that own a feature end to end, grouped into tribes of
  at most ~100; chapters keep craft standards per discipline and
  guilds spread practices across squads. GoTo groups squads into
  Product Development Groups with a program-management function above
  them. Bank Jago (via DKatalis) moved from component-based teams with
  a Product Owner each to self-managed squads — no designated EM/PM —
  after tech-team backlogs created coordination overhead.
- **Writing before building.** Google teams require an approved design
  doc before major work; Amazon starts from a PR/FAQ (press release
  written backwards from the customer) read silently in narrative
  memos instead of slide decks. The doc is the alignment mechanism,
  not a formality: most rework is prevented there, cheaply.
- **Review is knowledge sharing, not a gate.** Google's code-review
  chapters frame review as mentoring and bus-factor building, with
  small changes and fast turnaround. Traveloka squads run standups
  and fortnightly planning cross-functionally (designers who also code
  are normal there), and treat a fast feedback loop as a first-class
  engineering value.
- **Agents get the same org chart.** Anthropic's multi-agent research
  system is an orchestrator-worker pattern: a lead agent decomposes
  the question, spawns parallel subagents — each with an explicit
  objective, output format, and boundaries, because vague delegation
  duplicates work — then synthesizes. Their agent guidance adds the
  human version: start from the simplest workflow that works, use
  routing/parallelization/evaluator loops as patterns, and give the
  agent a way to verify its own work. A subagent with a vague brief
  behaves exactly like a squad member with one.

Translated to small teams, the transferable rules are:

1. One owner per slice and per decision (who decides, who must be
   asked, who is merely informed). One writer per file.
2. A one-page artifact before building: problem, user/customer,
   acceptance, non-goals. Scale the page to the stakes.
3. Small batches, fast peer review by someone who did not write it.
4. Standards live in a shared place everyone can read (this repo's
   docs), not in one person's head.
5. Evidence beats status: tests, demo, or metrics attached to the
   claim of done.

Per context:

- **Competition / hackathon team:** captain is the lead decider and
  integrator; a one-pager first (problem, demo criteria, freeze time);
  one person merges to main during the lock window; demo-able
  increment every few hours; 15-minute postmortem at the end.
- **Student group assignment:** every section has a named owner and a
  visible artifact, so free-riding is structurally impossible; work
  backwards from the rubric (the grader is the customer); swap-review
  each other's sections; integrate weekly, never the night before.
- **Family business with siblings/friends:** separate the roles from
  the relationships — decision rights and spend-approval thresholds
  written down; a weekly one-page narrative (numbers, problem,
  decision needed) read silently before discussion, Amazon-style;
  money decisions recorded in the same artifact, not in chat.

Further reading: *Software Engineering at Google*
(<https://abseil.io/resources/swe-book/html/ch10.html> design docs,
ch19 code review), Anthropic, "How we built our multi-agent research
system" and "Building effective agents" (anthropic.com/research,
anthropic.com/engineering), Bryar & Carr, *Working Backwards*,
Skelton & Pais, *Team Topologies*, Kniberg & Ivarsson, "Scaling Agile
@ Spotify" (spoti.fi/spotifyscalingmodel), and the Gojek, Tokopedia,
Traveloka, and DKatalis engineering blogs for Indonesian-scale
practice.

## Decision (2026-12-16)

No new tools. The skills adapt to the workflow already in the project:
its rules, tracker, and PR process win, and artifacts live where the
project already keeps them. In a new project with no established
workflow, these skills are the default workflow — one shared page first,
growing to a plan/spec artifact only when the work needs it, with evidence in
the task or PR. A `changes/<id>/` folder is one option for that default, not a
mandate to impose on a running project. Add templates or tooling only when a
real project repeats the same miss twice.
