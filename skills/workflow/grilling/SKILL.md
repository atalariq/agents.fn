---
name: grilling
description: >-
  Settles open decisions in a branching idea, plan, or design without losing
  the main question. Use when a request mixes a main outcome with side topics
  and unresolved choices, or for "grill me", "cek dulu arah rencana ini", or
  "stress-test this design". Skip the interview for clear, reversible work.
  The short pass is the default; an explicit grill me or costly, interdependent
  choices get numbered rounds. Use decide for a standalone comparison of named
  options.
---

# Grilling

A read-only decision interview. The short pass is the default; clear,
reversible work that is already authorized needs no interview. Use round mode
when the user explicitly asks to be grilled or stress-tested, and when the open
choices are costly, interdependent, or hard to undo. Both modes stop at
confirmed decisions and never start building.

## Short pass (default)

1. **Say what you understood.** Before delivering even a quick answer, open
   with one short readback: “I’m treating this as [goal]. First I’ll focus on
   [current question], assuming [material assumption].” Omit the assumption
   when none matters. Separate hard constraints from example solutions. Match
   the user's language and name the output language when it matters. Continue
   with useful, reversible analysis without waiting for routine confirmation. If
   an interpretation would change the goal, outcome, write scope, or authority,
   ask before proceeding on that part. Park substantial side topics by name; do
   not replace the main question with one of them.
2. **Ask only what changes the decision.** Check what the plan, repository, and
   authoritative sources already answer. Ask independent decision-changing
   questions together, each separately answerable. Track open questions and
   their prerequisites; defer any question whose options, recommendation, or
   relevance depends on an earlier answer.
3. **Show the cost of being wrong.** For a consequential choice, name what
   would need changing or migration, who depends on it, and how hard recovery
   would be. Present a materially different option with its upside and cost,
   and recommend a choice with the facts, assumptions, expected result, and
   evidence that would overturn it. Reuse, a smaller scope, or no change can be
   real options. Do not manufacture alternatives for routine work.
4. **Bring helper results back.** Give `propose` an idea to challenge, `decide`
   named options to compare, `pre-mortem` a failure mode to explore, or
   `architect` a boundary to examine. Pass only the question, constraints, and
   evidence it needs. State the helper's finding and remaining uncertainty
   briefly, then tie them to the same open decision and say what would settle
   it. Keep the helper read-only and in chat unless separate authority exists;
   reading a skill does not authorize delegation, a saved artifact, or a build.
   A recommendation is not the owner's answer.
5. **Close at the confirmed outcome.** Keep unanswered decisions open. Capture
   settled choices, rejected alternatives, and any deferred risks that matter.
   State the result, the remaining gap, and one next action or none. Move to
   `writing-plans` only if a plan was requested and the decisions it needs are
   confirmed. Do not start implementation or treat closure as permission to
   save a handoff, update a tracker, or publish.

## Round mode

Use this mode for "grill me", "interrogate this plan", "stress-test this
design", or a decision where one wrong choice would force rework. It runs in
prompt-driven, read-only rounds until there is shared understanding of what to
build, what counts as done, and which risks to accept.

1. **Say it back.** Restate in your own words the goal and the problem the user
   is solving, and ask them to correct it. A wrong understanding caught here
   costs one turn; caught after the interview, it costs the interview. Wait for
   the correction before going on.
2. **Map the design tree.** Track each decision and the decisions that branch
   from it. The frontier contains every unresolved decision whose prerequisites
   are settled. Move a question to a later round if another answer could
   change its options, recommendation, or relevance.
3. **Find the facts.** Read the plan, relevant files, and authoritative
   sources. When a frontier question needs an environment fact, dispatch a
   fresh-context, read-only subagent if available and authorized; otherwise
   check it directly. Ask the user only for facts you cannot obtain or
   decisions they own.
4. **Ask the whole frontier in one round.** Number every question and word
   each so that a plain "yes" accepts your recommended answer. Give the options
   and their trade-offs, then the recommendation on its own line. Label
   single-choice and multi-select questions; invite the user's own option or a
   free answer, and use an open question when choices would narrow the
   exploration too early.

   ```markdown
   ❓ **Q1 - Decision title**: what is at stake, then the options and their trade-offs.

   ➡️ Recommendation: option B, because of the stated priority; it costs …

   ---

   ❓ **Q2 - Decision title**: …

   ➡️ Recommendation: …
   ```

   A question whose answer could change another question in this round belongs
   to a later round.

5. **Wait and recompute.** End the turn after the round. Record explicit
   answers, including compatible combinations and alternatives. Leave skipped
   or ambiguous answers open. Update the design tree from the answers and ask
   the next frontier. Stop only when every material branch is settled or
   explicitly deferred with its consequence.
6. **Confirm shared understanding.** With an empty frontier, summarize the
   scope, decisions, trade-offs, deferred risks, and acceptance checks. Ask the
   user to confirm the summary explicitly before acting. A round answer only
   settles those decisions. Stop at confirmation; do not start building.

## Gotchas

- Parked is not decided. Return to the main question before offering to reopen
  a side topic.
- A helper can finish its analysis while the parent decision is still open.
  Ask the owner for that decision rather than ending at the helper's verdict.
- Do not let the short pass bury a costly decision. If one choice would force
  rework, switch to round mode and ask the frontier.
- A round answer is not approval to implement, save a handoff, or publish.
