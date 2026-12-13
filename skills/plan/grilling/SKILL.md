---
name: grilling
description: >-
  Builds shared understanding of an idea, plan, or design by exploring a
  design tree in rounds. Use for "grill me", "interrogate this plan", or
  "stress-test this design" to settle decisions and trade-offs before building.
---

# Grilling

Prompt-driven, read-only interview. Explore the design relentlessly until you
reach a shared understanding of what to build, what counts as done, and which
risks to accept.

1. **Say it back.** Before mapping anything, restate in your own words the goal
   and the problem the user is solving, and ask them to correct it. A wrong
   understanding caught here costs one turn; caught after the interview, it
   costs the interview. Wait for the correction before going on.
2. **Map the design tree.** Track each decision and the decisions that branch
   from it. The frontier contains every unresolved decision whose prerequisites
   are settled. Move a question to a later round if another answer could change
   its options, recommendation, or relevance.
3. **Find the facts.** Read the plan, relevant files, and authoritative sources.
   When a frontier question needs an environment fact, dispatch a fresh-context,
   read-only subagent if available and authorized; otherwise check it directly.
   Ask the user only for facts you cannot obtain or decisions they own.
4. **Ask the whole frontier in one round.** Number every question. Present
   plausible options with concrete trade-offs before giving your recommended
   answer. Label single-choice and multi-select questions; invite an option of
   the user's own or a free answer. Use an open question when choices would
   narrow the exploration prematurely.

   ```markdown
   **Q1 · Decision title (choose one / choose any / open)**

   - **A.** Option and trade-off
   - **B.** Option and trade-off
   - **Other:** describe your preference.

   **Recommendation:** B, because of the stated priority; the cost is …
   ```

5. **Wait and recompute.** End the turn after the round. Record explicit
   answers, including compatible combinations and alternatives. Leave skipped
   or ambiguous answers open. Update the design tree from the answers and ask
   the next frontier. Stop only when every material branch is settled or
   explicitly deferred with its consequence.
6. **Confirm shared understanding.** With an empty frontier, summarize the
   scope, decisions, trade-offs, deferred risks, and acceptance checks. Ask the
   user to confirm the summary explicitly before acting. A round answer only
   settles those decisions. Stop at confirmation; do not start building.
