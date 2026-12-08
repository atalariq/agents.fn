---
name: grilling
description: >-
  Resolves open decisions in an idea, plan, or design through rounds of
  independent questions. Use for "grill me", "interrogate this plan", or
  "stress-test this design" when the user wants to settle dependencies before
  building. Hands the settled decisions to `writing-plans`.
---

# Grilling

Read-only interview. Resolve the decisions that would change what gets built,
what counts as done, or what risk the owner accepts. Facts are your job;
decisions are the owner's.

1. **Gather facts.** Read the idea, plan, relevant files, and authoritative
   sources with read-only tools. Settle factual questions from evidence. When a
   material fact is unavailable, name the gap and ask only if the owner can
   supply it or choose how to handle it.
2. **Find the frontier.** Track settled decisions, open decisions, and what
   each open decision depends on. Check scope, success criteria, assumptions,
   trade-offs, and failure modes. A question is ready when its prerequisites
   are settled and no other answer in the round could change its framing,
   recommendation, or relevance. Drop questions the evidence or an earlier
   decision already answers.
3. **Ask one round.** Batch ready, independent questions in a short numbered
   list. Ask one when only one is ready. Frame each as a recommendation the
   owner can accept with "yes": "Use X for Y? Yes is my recommendation because
   ...; the trade-off is ...". Invite a correction or an alternative. Keep
   dependent questions out of the round.
4. **Wait and recompute.** End the turn after the round. Record explicit
   answers and leave skipped or ambiguous items open. Recompute the frontier
   from the answers. Repeat until every material decision is agreed or
   explicitly deferred as a named risk that does not block the scope.
5. **Hand off the decisions.** Summarize the goal, the settled decisions, the
   rejected alternatives and why, the deferred risks, and the checks that would
   prove the result. Ask for confirmation of the decisions, not of the whole
   implementation. Then hand the summary to `writing-plans`; do not start
   building.

A "yes" to a round approves only those decisions. If the owner wants to build
without a written plan, say what will be lost: the next session will have to
reconstruct the intent.
