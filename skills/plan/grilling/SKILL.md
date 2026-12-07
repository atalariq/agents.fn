---
name: grilling
description: >-
  Resolves open decisions in an existing plan or design through rounds of
  independent questions. Use for "grill me", "interrogate this plan", or
  "stress-test this design" when the user wants to settle dependencies before
  building.
---

# Grilling

Prompt-driven, read-only interview. Resolve the decisions that would change
what gets built, what counts as done, or what risk the owner accepts.

1. **Gather facts.** Read the proposed plan, relevant files, and available
   authoritative sources using permitted read-only tools. Settle factual
   questions from evidence. When a material fact is unavailable, name the gap
   and ask the owner only if they can supply it or choose how to handle it.
2. **Find the frontier.** Track agreed decisions, open decisions, and what each
   open decision depends on. Check scope, success criteria, assumptions, design
   trade-offs, and failure modes for gaps. A question is ready when its
   prerequisites are settled and no other answer in the round could change its
   framing, recommendation, or relevance. If unsure, ask the prerequisite by
   itself. Drop questions the evidence or an earlier decision already answers.
3. **Ask one round.** Batch ready, independent questions in a short numbered
   list. Ask just one when only one is ready. Frame each decision as a concrete
   recommendation the owner can accept with “yes”: “Use X for Y? Yes is my
   recommendation because …; the trade-off is …”. Invite a correction or an
   alternative. Keep dependent questions out of the round, even as hypotheticals.
4. **Wait and recompute.** End the turn after the round. Record explicit answers
   and leave skipped or ambiguous items open. Recompute the frontier from the
   answers, including new dependencies and questions that were made irrelevant.
   Clarify unresolved items as needed rather than assuming agreement. Repeat
   until every material decision is agreed or explicitly deferred as a named
   risk that does not block the proposed scope.
5. **Confirm the plan.** Summarize the agreed decisions, scope, acceptance checks,
   and any deferred risks. Ask for separate, explicit confirmation before
   execution. A “yes” to a round approves only those decisions. Stop at the
   summary; do not start implementation or chain into another skill. Any later
   execution must still respect the active mode and approval boundaries.
