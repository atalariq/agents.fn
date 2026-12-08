---
name: review-plan
description: >-
  Reviews an existing plan or spec for build readiness and returns
  severity-ranked findings. Use for "review this plan before we build" or
  "is this spec implementable?" The review is read-only.
---

# Review a plan

1. **Read like a new implementer.** Identify the artifact and revision
   reviewed. Read it once without filling gaps from the planning conversation.
   Then confirm its claims against linked requirements, decisions, repository
   files, and checks. Cite missing inputs instead of assuming them.
2. **Walk the critical path.** Check that dependencies exist, proof precedes
   risky or owner-only actions, and writers cannot collide. Check for missing or
   circular prerequisites, scope creep, and compatibility or rollback gaps.
3. **Test the proof.** For each acceptance criterion, check that the procedure
   exercises the real entry point and has an observable pass condition that can
   tell a correct result from a plausible wrong one. Check that the plan's
   "done looks like" example matches the proof, and that the "wrong but
   plausible" example is actually rejected. Check that each command exists at
   the named revision or has a step that creates it.
4. **Report in order.** For each finding give **severity, `path:line` or
   heading**, the evidence, what breaks or remains unproven, and the smallest
   correction. Use **Blocker** for an unsafe or infeasible prerequisite,
   **Major** for a material behavior, scope, or verification gap, and **Minor**
   for local ambiguity that does not stop work. Separate verified
   contradictions from unanswered questions.

Report **Ready** only when every criterion has a usable proof and no Blocker or
Major remains. Otherwise name the findings or missing evidence that block
readiness. If there are no findings, say so for the inspected revision. Return
the review in chat.
