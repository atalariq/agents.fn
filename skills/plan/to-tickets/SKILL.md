---
name: to-tickets
description: >-
  Splits a spec into draft tickets with one writer per scope, acceptance checks,
  and dependency order. Use for a team or a multi-slice change; skip it for a
  single builder who can follow `writing-plans`.
---

# Split a spec into tickets

1. **Slice.** Link the source spec and split it into independently verifiable
   outcomes. Keep tests with the behavior they prove when the same writer owns
   both. Carry forward exclusions and owner actions. If a decision is open,
   block only the tickets that depend on it.
2. **Write cards.** Give each card a title, stable draft ID, outcome, one owner
   or proposed owner role, exact repo-relative write paths, and `Depends on`
   IDs or real task refs. Add **Acceptance** (command, working directory,
   expected result, or a repeatable manual check), **Lane** (`ready` or
   `blocked`), **Evidence** (receipt to attach, marked pending until observed),
   and **Blocked reason** (unmet prerequisite and who can clear it, or `none`).
3. **Order.** Put prerequisites first. Treat file or directory overlap as
   shared scope: one writer, or an ordered handoff before another writer
   starts. Mark cards parallel only when their write scopes are disjoint and
   neither needs the other's result. Check for cycles and map every spec
   acceptance criterion to at least one card.
4. **Hand off.** Each ready card must be pickable on its own, and every blocked
   card must say what unlocks it. Return Markdown drafts in chat or at the
   requested path. Leave queue creation, dispatch, and merging to separate
   requests.

For one builder, use `writing-plans` instead. Tickets are a coordination tool,
not a ritual.
