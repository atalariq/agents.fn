# Scenarios

Concrete use cases with the chain to run and a first prompt to type. For the
one-line "when to use" of every skill, see [how-to.md](how-to.md); for skill
groups and facts, [reference.md](reference.md).

## How to start a skill

- In Pi, type `/skill:<name>` (or mention `$<name>` in prose). In other harnesses
  the description decides; any phrasing that matches it works.
- `ship`, `retro`, and `card-approve` are manual-only: the model never starts
  them. Everything else can fire from a matching prompt.
- A chain below is a reading path, not a mandatory pipeline. Skip a step whose
  decision is already settled, and stop when the outcome is reached.
- Give the skill the artifact (path or paste), the constraint, and what "done"
  means. Without those three, the skill has to guess.
- Answers come in the language of the prompt; skills work in English and
  Indonesian.

## Starting from an idea

| You have | Chain | First prompt |
|---|---|---|
| An idea you are about to commit to | `propose` → (`grilling`) → `writing-plans` | "I want to build X. Challenge the idea before I start." |
| Two or more named options | `decide` | "Choose A or B for this case; compare the costs." |
| A branching plan with open choices | `grilling` (round mode) → `writing-plans` | "Grill me on this plan; here is the document." |
| A vague report, issue, or message | `triage` → `grilling` → `writing-plans` | "Triage this report: scope, acceptance, and readiness." |
| A product idea that needs funding or a go/no-go | `product-discovery` → `product-brief` | "Write a product brief for X and say what would falsify the idea." |
| A product problem before shaping the solution | `product-discovery` | "Design user interviews and validation criteria for problem X." |
| An interface or business boundary | `architect` | "Write an ADR for the boundary between modules A and B." |
| A team or several writers need one spec | `to-spec` → `orchestrate` | "Turn this decision into a spec with one ticket per slice." |
| An agreed plan that should survive failure | `pre-mortem` | "Run a pre-mortem on this plan: what is most likely to make it fail?" |
| A plan a stranger must build from | `review-plan` | "Review this plan before implementation; what does it leave unspecified?" |
| Work to split across agents without collisions | `orchestrate` | "Split this work into lanes; no two writers should touch the same file." |

## Building and shipping code

| You have | Chain | First prompt |
|---|---|---|
| One clear, authorized change | `implement` → `verify` → `review-diff` | "Implement change X in this file, then verify it." |
| Behavior that should be driven by a test | `tdd` → `verify` | "Write a failing test for this bug first, then fix it." |
| A failure whose cause is unknown | `diagnose` → `tdd` → `verify` | "Debug this flaky test and find its root cause." |
| A diff polluted by AI noise | `deslop` | "Deslop this diff without changing behavior." |
| Acceptance evidence from real entry points | `verify` | "Verify this change through the real entry point." |
| A patch that needs review against its base | `review-diff` | "Review this diff against main; rank findings by severity." |
| A whole repo audit or deletion candidates | `review-diff` (repo audit) | "Audit this repo; what can be removed?" |
| A PR that should be easy to review | `make-pr-easy-to-review` | "Make this PR easy to review; map the diff and commit sequence." |
| A verified change ready to release | `ship` (manual) → `handoff-write` | "/skill:ship" |
| Work interrupted mid-way | `handoff-write` / `handoff-read` | "Write a handoff for the next session." / "Read this handoff and continue." |
| A finished work item to learn from | `retro` (manual) | "/skill:retro" |
| A daily accountability report | `standup` | "Prepare a standup from the git log and task queue." |

## Design and interface

| You have | Chain | First prompt |
|---|---|---|
| A new page, screen, or flow | `ux-design` → `design-ui` | "Design this onboarding flow, then mock it up in code." |
| A UI brief with no decided look | `design-ui` | "Design this pricing page; list its states before drawing." |
| Existing UI that feels off | `design-ui` (critique) | "Critique this existing UI; fix and report the findings." |
| UX research or validation needed before UI | `ux-design` | "Create a research plan and wireframe for this flow." |

## Writing, editing, explaining

| You have | Chain | First prompt |
|---|---|---|
| New Indonesian text (caption, blog, email, microcopy, thesis) | `prose-id` | "Tulis caption Instagram untuk produk ini, 3 varian." |
| Existing text that sounds like a machine | `prose-edit` | "Make this text sound human without changing the numbers." |
| A long document to digest for one reader | `explain` (digest) | "Summarize this document for a CFO deciding whether to renew." |
| An idea, code, or error to explain at one level | `explain` | "Explain this error to a junior developer; identify its root cause." |
| A passage to survive a WhatsApp group | `to-wa` | "Format this for the team WhatsApp group." |
| A skill to author or review | `writing-skills` | "Review this SKILL.md's description and content." |
| A claim to check against sources | `source-audit` | "Audit this article: is it credible, and why?" |
| A question needing a cited note | `research` | "Research X using primary sources and write a linked note." |
| An external skill to compare with this library | `adopt-skill` | "Should this skill be adopted into the repo?" |
| A cheap model to judge against the baseline | `benchmark-models` | "Benchmark inexpensive opencode-go models on this corpus." |

## Learning

| You have | Chain | First prompt |
|---|---|---|
| A source to understand by questioning | `distill` → `card` → `card-approve` (manual) | "Teach this chapter through questions, then write it into the note." |
| A note whose Q/A or cloze pairs are filled | `card` → `card-approve` (manual) | "Make Anki cards from this note, then prepare them for sync." |
| An idea you want explained simply | `explain` | "Explain this concept to a high-school student using an analogy." |

## Running agents and machines

| You have | Chain | First prompt |
|---|---|---|
| Long-running commands, other agents, remote machines, Herdr window | `herdr-core` | "Run this build in a herdr-core terminal and report when it finishes." |

## Prompt patterns that work

- **State the artifact.** "In `docs/plan.md`" beats "the plan from earlier".
- **State the boundary.** What may change, what must not, and whether the
  output may be written to disk.
- **State acceptance.** "Done when test X passes and Y is unchanged".
- **One decision per turn.** When a skill asks a round, answer by number:
  "1 yes, 2 option B, 3 no because …".
- **Stop and confirm.** `grilling` ends with a confirmation gate; a confirmed
  plan goes to `writing-plans`, not straight to code.

## If the answer is not enough

- The skill missed your case: say which part of the answer was wrong, and the
  skill redoes that part.
- You are unsure which skill fits: read [how-to.md](how-to.md) or describe your
  task and let the model pick from the descriptions.
- A helper answer does not settle the decision: return to the main skill and ask
  the owner; a helper's recommendation is not approval.
