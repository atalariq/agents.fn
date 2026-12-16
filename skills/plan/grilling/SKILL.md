---
name: grilling
description: >-
  Settles open decisions in a branching idea, plan, or design without losing
  the main question. Use when a request mixes a main outcome with side topics
  and unresolved choices, or for "grill me", "cek dulu arah rencana ini", or
  "stress-test this design". Skip the interview for clear, reversible work.
  Use decide for a standalone comparison of named options.
---

# Grilling

A read-only decision interview. The short pass is the default; clear,
reversible work that is already authorized does not need an interview.

1. **Say what you understood.** Before delivering even a quick answer, open
   with one short readback: “I’m treating this as [goal]. First I’ll focus on
   [current question], assuming [material assumption].” Omit the assumption
   when none matters. Separate hard constraints from example solutions. Match
   the user's language and name the output language when it matters. Continue
   with useful, reversible analysis without waiting for routine confirmation. If an interpretation would change the goal, outcome,
   write scope, or authority, ask before proceeding on that part. Park substantial
   side topics by name; do not replace the main question with one of them.
2. **Ask only what changes the decision.** Check what the plan, repository, and
   authoritative sources already answer. Default to a short pass with at most
   one decision-changing question. Deepen only for costly or interdependent
   choices. Track open questions and their prerequisites; defer any question
   whose options, recommendation, or relevance depends on an earlier answer.
3. **Show the cost of being wrong.** For a consequential choice, name what
   would need changing or migration, who depends on it, and how hard recovery
   would be. Present a materially different option with its upside and cost,
   and recommend a choice with the facts, assumptions, expected result, and
   evidence that would overturn it. Reuse, a smaller scope, or no change can
   be real options. Do not manufacture alternatives for routine work.
4. **Bring helper results back.** Give `propose` an idea to challenge, `decide`
   named options to compare, `pre-mortem` a failure mode to explore, or
   `architect` a boundary to examine. Pass only the question, constraints,
   and evidence it needs. State the helper's finding and remaining uncertainty
   briefly, then tie them to the same open decision and say what would settle
   it. Keep the helper read-only and in chat unless separate authority exists;
   reading a skill does not authorize delegation, a saved artifact, or a build.
   A recommendation is not the maintainer's answer.
5. **Close at the confirmed outcome.** Keep unanswered decisions open. Capture
   settled choices, rejected alternatives, and any deferred risks that matter.
   State the result, the remaining gap, and one next action or none. Move to
   `writing-plans` only if a plan was requested and the decisions it needs are
   confirmed. Do not start implementation or treat closure as permission to
   save a handoff, update a tracker, or publish.

## Gotchas

- Parked is not decided. Return to the main question before offering to reopen
  a side topic.
- A helper can finish its analysis while the parent decision is still open.
  Ask the maintainer for that decision rather than ending at the helper's verdict.
