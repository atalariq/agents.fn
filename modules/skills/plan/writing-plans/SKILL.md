---
name: writing-plans
description: >-
  Turns a spec into an ordered implementation plan with dependencies,
  checkpoints, rollback, and owner gates. Use for “write the implementation
  plan” or “how should we execute this spec?” Use to-tickets for draft cards.
---

# Write an Implementation Plan

1. **Anchor to the spec.** Link its path or version and any relevant ADRs,
   runbooks, and repository gates. Carry forward scope, exclusions, and
   acceptance criteria. Verify paths, commands, fixtures, and target
   environments against the repository. State every assumption the plan
   depends on. If a missing decision changes scope, behavior, or authority,
   mark its dependent steps blocked and name who resolves it.
2. **Sequence the work.** Use the repository's plan format or numbered
   Markdown steps. For each step record the outcome, prerequisite IDs,
   exact write paths, one writer or proposed owner, and the checkpoint:
   command and working directory or repeatable procedure, expected result,
   and which criterion it proves. Use existing documented commands; if a
   check must be built, name the prerequisite and mark it pending. Put
   prerequisites first and mark steps parallel only if they are independent
   and have disjoint write paths. Serialize shared paths and name the handoff.
3. **Place gates and rollback.** Put push, merge, deploy, and other
   owner-only actions after their evidence checkpoints. Name the owner,
   exact candidate, target, and required approval. For risky steps, state
   the stop condition, recovery procedure
   and last known good state, and how to verify recovery. Identify any
   irreversible step before its gate; a code rollback may not restore data.
4. **Check and hand off.** Account for every acceptance criterion with a
   checkpoint or a blocker. Include the documented repository gate if one
   exists. Save the plan at the requested or documented path, or return it
   in chat. Suggest `review-plan` and stop at the plan.
