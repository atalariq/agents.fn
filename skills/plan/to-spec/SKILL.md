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
   exclusions, compatibility, owner actions), **Alternatives** (viable options
   and trade-offs), **Decision** (chosen behavior and why), **Consequences**
   (cost, operational change, rollback), and **Acceptance**.
3. **Make acceptance testable.** For each criterion, give a repository command
   and working directory, or a repeatable manual procedure, plus the expected
   result. Add the example of a correct result and the example of a plausible
   wrong result. Label checks that still need to be built.
4. **Review.** Read the draft as an implementer who did not hear the
   conversation. Fix gaps or name the remaining decision and its owner.

Done when the spec is buildable without re-deciding scope or behavior, or is
explicitly a draft with its blockers. Return it in chat or at the requested
path. For one builder, use `writing-plans`; do not write both.
