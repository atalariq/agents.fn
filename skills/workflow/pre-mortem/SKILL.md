---
name: pre-mortem
description: >-
  Tests an agreed plan by imagining it has already failed, then works backward
  to find plausible causes and concrete mitigations. Use for "run a pre-mortem"
  or "what could go wrong with this plan?" before execution.
---

# Pre-mortem

Assume the plan has already failed in a way that matters, then work backward to
what happened. The shift from "what might go wrong" to "what happened" surfaces
specific mechanisms instead of generic risks.

## Setup

Open with one sentence that sets the future point and the failure, for example:
"It is six months from now, and the plan failed in a way that mattered. What
happened?"

## Work

1. **Generate 5-7 distinct failures.** Name the mechanism, not just the
   outcome. Include execution, assumption, external, people, and timing failures
   where they apply. Do not split one cause into two scenarios.
2. **Rate each failure.** Give likelihood (`Low`, `Medium`, `High`), impact
   (`Recoverable`, `Serious`, `Fatal`), and the earliest warning sign the team
   would see in the first 30 days.
3. **Prioritize.** Pick the two scenarios that would be hardest to recover from
   and the one most likely to happen. Say why.
4. **Mitigate.** For each high-priority scenario, propose one concrete change
   to the plan that reduces the risk. "Monitor closely" is not a mitigation;
   name the structural change, owner, or check.
5. **Name the one unknown.** State the single question that could invalidate
   the plan and who can answer it.

## Output

Use this template:

**Setup:** [one sentence framing the failure]

**Failure scenarios:**

| # | What happened | Likelihood | Impact | Early warning sign |
| --- | --- | --- | --- | --- |
| 1 | [specific failure] | Low/Medium/High | Recoverable/Serious/Fatal | [what you would see early] |

**Hardest to recover from:** Scenarios [X] and [Y] because [reason].

**Most likely:** Scenario [Z].

**Changes before starting:**
1. [Concrete mitigation for the top risk]
2. [Concrete mitigation for the second risk]

**One question before committing:** [The biggest unknown and who can answer it]

## Gotchas

- A scenario that is only a restatement of another is not a second risk; merge
  it or replace it with a different mechanism.
- Rate the plan the user actually has, not a generic project. If a failure
  depends on a fact you do not know, name the fact instead of inventing a
  likelihood.
- Stop at 1-2 changes the user should make now. A long list of hypothetical
  mitigations hides the one that matters.
