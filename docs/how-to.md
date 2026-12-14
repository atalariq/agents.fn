# How to choose a path

The index for this repository's documentation. Pick the page by the question
you have, not by the order it is listed.

- **One small change, start to finish** → [tutorial.md](tutorial.md)
- **Which skill, and when to write a plan** → this page, below
- **What each skill is for, and how routing works** → [reference.md](reference.md)
- **Why the workflow is shaped this way** → [explanation.md](explanation.md)
- **Approve once, dispatch, and carry the task to another machine** → [approved-work.md](approved-work.md)
- **Coordinate a change across people and agents** → [multiplayer.md](multiplayer.md)

## The loop

Decide, plan, build, prove, deliver. Repeat.

| Situation | Start with | Why |
| --- | --- | --- |
| The outcome is still unclear | `propose` | Explore before naming a solution. |
| Two or three options are named | `decide` | Compare what exists; do not generate more. |
| A branching request has open decisions | `grilling` | Keep the main question in focus and deepen only when needed. |
| The decisions are settled and a plan is requested | `writing-plans` | One plan a cheaper builder can follow. |
| A team or several slices | `to-spec` | Coordination, not ritual. |
| The change is small and clear | `implement` or `tdd` | Do not run a plan ritual over a one-file fix. |
| A bug's cause is unknown | `diagnose` | Reproduce and isolate before proposing a fix. |
| A diff is ready | `verify`, then `review-diff` | Prove it, then review it. |
| The session is ending | `handoff-write` | The next session needs the state and the proof. |

`research` and `source-audit` supply evidence at any point. `ship` runs the
whole sequence when you invoke it. `retro` closes a finished piece of work.

## One plan, not a chain

The plan is the handoff. It carries the goal, the decisions already made, the
rejected alternatives, the write scope, an example of a correct result, an
example of a plausible wrong result, and the proof that tells them apart.

A builder should be able to start from the plan alone. If the plan needs the
planning conversation to make sense, it is not done.

`review-plan` is how that gets tested, and the test only holds if the reader is
truly outside: a fresh context that never sees the conversation, and another
model family when one is available. A reviewer on the author's own weights
shares the author's blind spots; a reviewer holding the conversation absorbs the
gaps it was supposed to catch. That is why `review-plan` reports a **Missing**
list rather than only a verdict, and why the reviewer role runs on a different
family from the builder.

`to-spec` exists for a team or a change with several writers: it writes the
decision record and slices it into tickets. For one builder they add paperwork
without adding proof. Use `writing-plans` instead.

## Match the weight to the size

Pick the plan by what could go wrong, not by habit. The same loop covers a
one-file fix and a multi-week build; only the paperwork changes.

| Size | Plan | What you are protecting |
| --- | --- | --- |
| One file, one writer, outcome obvious | none; go to `implement` or `tdd` | nothing a plan would add |
| Several files, one writer | `writing-plans` | the builder's understanding of intent |
| Several writers, or work that lands in slices | `to-spec`, which slices into tickets | writers colliding on one file |
| You cannot describe the outcome yet | `grilling` first, then the plan | building the wrong thing well |
| A competition, a deadline, or someone else's spec | the shortest plan that still names the proof | the one thing that cannot be rushed |

Under time pressure, compress the plan and never the proof. A short plan with a
real check beats a thorough plan with a hopeful one. Dropping the proof to hit a
deadline is how a rushed change becomes a second, unplanned change.

For a competition or a fixed brief, the acceptance comes from outside: read the
judging criteria before writing the plan, and make the proof measure what the
brief measures, not what is easy to check.

## Three routes through the loop

The loop is the same; the route depends on what you are making. Each row names
the skill that does the work and the gate that stops you from skipping it.

**A thesis, a paper, or coursework.**

| Step | Skill | Gate |
| --- | --- | --- |
| Narrow the question | `propose`, then `grilling` | one answerable question, not a topic |
| Read the field | `research`, `source-audit` | every claim has a source you judged, not just found |
| Design the method | `architect` | the rejected designs are written down with their cost |
| Plan the writing | `writing-plans` | chapters have acceptance, not word counts |
| Draft | `prose-id` | the academic references carry register and citation shape |
| Review | `review-plan`, then `prose-edit` | a reader who did not see your notes can follow the argument |

Start the literature matrix before the first paragraph. Writing first and
sourcing later produces a document whose claims you cannot defend, and no
editing pass fixes that.

**A product or a business.**

| Step | Skill | Gate |
| --- | --- | --- |
| Decide what to build | `propose`, `decide` | the rejected option is named with its cost |
| Scope the first slice | `triage`, then `writing-plans` | the slice has a proof, not a roadmap |
| Build | `implement` or `tdd`, then `verify` | the real entry point ran |
| Review | `review-diff` | a release assessment for material changes, with a fresh reviewer when needed and authorized |
| Release | `ship` | every stop condition is cleared by the owner |

Pricing, positioning and market choice are outside this library. It decides how
to build and how to prove it, not what is worth selling.

**A piece of content.**

| Step | Skill | Gate |
| --- | --- | --- |
| Find the claim | `research` or `source-audit` | the claim survives before it is written |
| Choose the angle | `propose` | one reader and one reason to read it |
| Write | `prose-id` for Indonesian, `technical-writing` for docs and PR text, `prose-edit` for a draft in any language | the checker passes with `--ketat` |
| Adapt the medium | `to-wa`, or the platform's own format | markup matches what the platform renders |
| Close | `retro` | one improvement backed by evidence, or a reason for none |

There is no publishing cadence skill here. A schedule is a calendar, not a
skill, and inventing one would add a gate nobody asked for.

What the three routes share: a gate at the end of every row. A route without a
gate is a wish list, which is why each table names one rather than a
recommendation.

## No Plan mode in Pi

Pi runs in Normal mode. Use `grilling` for the decision interview and
`writing-plans` for the plan. There is no read-only toggle to manage and no
second tool policy to keep in sync.

OpenCode has its own Plan agent. Use it when you want the harness to enforce a
read-only boundary, for example while exploring a risky migration. The workflow
does not require it; the plan and the proof are what keep the work honest.

## Running a grilling interview

For a branching request with open decisions, `grilling` starts by stating the
goal it inferred, what it will focus on, and any assumption that matters. It
answers what it safely can, parks side topics, and normally asks at most one
question that changes the decision. It goes deeper when choices are costly to
undo or depend on each other. A clear, reversible change needs no interview.

A helper can compare options or surface risks, but its answer returns to the
open decision; it is not approval. The interview closes with settled choices,
remaining gaps, and the next action, if any. A confirmed decision goes to
`writing-plans` only when a plan is requested, not straight to implementation.

## Shipping a change

`ship` is manual: run it yourself (`/skill:ship` in Pi). When invoked, it reads
the latest in-scope artifact and resumes at its first unfinished step without
asking you to pick a skill. A clear small patch goes straight to `implement`
and `verify`; an unknown bug starts at `diagnose`; a verified diff goes to
`review-diff`. A supported blocker inside the approved scope goes back through
fix, verification, and targeted review.

`ship` stops, and hands back to you, when:

- the next step would change the scope of the request;
- required evidence cannot be obtained or a material issue persists after correction;
- the step needs a decision or new permission, including delegation, a new
  model route, push, activation, deployment, or secret edits;
- the work reaches its final checkpoint.

`retro` stays manual. `ship` names it and stops rather than running it. The
routing table is in [reference.md](reference.md).

## Adding a skill

Add one directory under `skills/<group>/<slug>/` with a `SKILL.md`. The
frontmatter needs `name` and `description`; add
`disable-model-invocation: true` if the skill must not be chosen by a model.
`python3 scripts/check-skills.py` validates the shape. Keep the slug identical
to the directory name: installers, relative links, and Pi's deduplication
depend on it.
