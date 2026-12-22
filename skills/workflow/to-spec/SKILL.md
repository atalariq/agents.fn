---
name: to-spec
description: >-
  Turns a settled decision into a buildable spec for a team or a multi-slice
  change. Use when several people or agents will work from the same document,
  or when the decision record needs alternatives and consequences. For one
  builder, use `writing-plans` instead.
---

# Turn a decision into a spec

1. **Ground.** Extract the desired outcome and the decisions already made.
   Point to the task, conversation, and authoritative repo files instead of
   reprinting them. Separate requirements from assumptions. If an unresolved
   choice would change behavior, scope, or acceptance, present the decision and
   a recommendation; mark the spec as a draft until it is settled.
2. **Design.** Use the repository's decision-record format if it has one.
   Cover **Problem** (who needs what and why), **Constraints** (scope,
   exclusions, compatibility, maintainer actions), **Alternatives** (viable options
   and trade-offs), **Decision** (chosen behavior and why), **Consequences**
   (cost, operational change, rollback), and **Acceptance**.
3. **Make acceptance testable.** For each criterion, give a repository command
   and working directory, or a repeatable manual procedure, plus the expected
   result. Add the example of a correct result and the example of a plausible
   wrong result. Label checks that still need to be built.
4. **Slice into tickets.** Split the spec into independently verifiable
   outcomes. Give each one a title, a stable draft ID, the outcome, one owner or
   proposed owner role, exact repo-relative write paths, and `Depends on` IDs.
   Add **Acceptance** (command, working directory, expected result, or a
   repeatable manual check), **Lane** (`ready` or `blocked`), **Evidence** (the
   receipt to attach, marked pending until observed), and **Blocked reason** (the
   unmet prerequisite and who can clear it, or `none`). Put prerequisites first.
   Treat overlapping paths as shared scope: one writer, or an ordered handoff.
   Mark tickets parallel only when their write scopes are disjoint and neither
   needs the other's result. Check for cycles, and map every acceptance criterion
   to at least one ticket. Skip this step when nobody else will pick the work up.
5. **Review.** Read the draft as an implementer who did not hear the
   conversation. Fix gaps or name the remaining decision and its owner.

Done when the spec is buildable without re-deciding scope or behavior, or is
explicitly a draft with its blockers. Return it in chat or at the requested
path. For one builder, use `writing-plans`; do not write both.

## Gotchas

- A spec with untestable acceptance criteria is a draft; add the command or
  repeatable manual check and the expected result.
- Two tickets with overlapping write paths are one lane or an ordered handoff,
  never parallel work.
- Do not write a spec and a plan for the same one-builder change; use
  `writing-plans` instead.
