---
name: writing-plans
description: >-
  Writes the one implementation plan that a cheaper builder can follow without
  re-deciding intent. Use for "write the implementation plan", "turn this into
  a brief", or after `grilling` settles the decisions. Use `to-spec` only for a
  team or a multi-slice change; it writes the spec and slices it into tickets.
---

# Write the plan

One plan, one file or message. The builder should be able to start from the
plan alone, without the planning conversation.

1. **Anchor.** Link the request, the decision record, the repository, the base
   revision, and the target branch. Carry forward the scope, exclusions, and
   acceptance criteria. State every assumption the plan depends on. If a
   missing decision changes scope, behavior, or authority, mark the dependent
   steps blocked and name who resolves it.
2. **Write the brief.** Use these headings:
   - **Goal.** The behavior the user will see, in one or two sentences.
   - **Decisions.** What is settled, what was rejected, and why. This is the
     part that stops the builder from re-litigating intent.
   - **Write scope.** Exact paths the builder may change, and paths it must
     leave alone.
   - **Done looks like.** One concrete example of a correct result, and one
     example of a result that looks plausible but is wrong.
   - **Proof.** The command or procedure that distinguishes the two, run
     through the real entry point. Name the working directory, the revision or
     pin state it ran at (`git rev-parse HEAD`, `just dev-pins status`), and
     the expected result. A proof whose revision is unstated does not count
     yet. If a check must be built, say so and mark it pending.
   - **Steps.** Ordered changes with one writer per scope. Put prerequisites
     first. Mark steps parallel only when their write paths are disjoint. State
     the signatures or interfaces that adjacent steps must agree on, so two
     steps written apart still fit. For a step that fixes a bug, say what fails
     before the step and passes after it, and the commit that ends it.
   - **Open items.** Unresolved decisions, maintainer-only actions, and risks.
3. **Make it auditable.** Every acceptance criterion gets a proof. Every proof
   names the command, the working directory, and the expected result. A check
   that cannot fail is not a proof. Keep the plan short enough to review in one
   sitting; move long examples to a linked file. Write each proof row so that
   **exit 0 means pass** — negate a check that expects no output, or the runner
   will read success as failure. `python3 scripts/run-proof.py <plan.md>` runs the
   table and returns non-zero when a row fails. A host that installed only the
   skills does not have that script, so the plan must stand without it: run each
   row's command from its named directory and treat exit 0 as the pass.
4. **Review before handoff.** Give the plan to a reviewer that never saw this
   conversation: a fresh context, and another model family when one is available
   and authorized. If a step needs a fact that is not in the plan or the repo,
   add it or mark the step blocked. Run `review-plan` when the change is large or
   the cost of a wrong start is high. A plan that only makes sense next to the
   conversation is not finished, however good the conversation was.
5. **Hand off.** Give the builder the plan, not the full transcript. Name the
   model and effort for the first attempt. Start with the cheaper model at
   `high`; raise effort to `max` before switching models. Stop at the plan.

For a team or a change that needs several tickets, `to-spec` writes the
decision record and slices it into tickets. The plan still carries the same
proof and the same one-writer rule.

## Gotchas

- Write each proof row so **exit 0 means pass**. A check that expects no output,
  such as a `grep` for a removed name, exits 1 on success and needs `!`.
- A plan that names no working directory fails its own proof when the runner
  starts somewhere else. Name it even when every row shares one.
- The pass-condition column is prose. A runner executes the commands and prints
  that column; nothing grades it, and no tool should pretend to.
