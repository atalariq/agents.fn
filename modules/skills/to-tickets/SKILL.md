---
name: to-tickets
description: >-
  "Split this spec into tickets".
  Drafts executable cards with a single writer per scope, acceptance evidence,
  and dependency order.
---

# Split a spec into tickets

1. **Slice.** Link the source spec and split it into independently verifiable outcomes. Keep tests with the behavior they prove when the same writer owns both. Carry forward exclusions and owner gates. If a decision is open, block only the cards that depend on it.
2. **Write cards.** Give each card a title, stable draft ID, outcome, one owner or proposed owner role, exact repo-relative write paths, and `Depends on` IDs or real task refs. Add **Acceptance** (command, working directory, expected result; use a repeatable manual check when needed), **Lane** (`ready` or `blocked`), **Evidence** (receipt to attach, marked pending until observed), and **Blocked reason** (unmet prerequisite and who can clear it, or `none`). A ready card has its inputs and permissions in place; an owner-only step belongs to the owner.
3. **Order.** Put prerequisites first. Treat file/directory overlap as shared scope: consolidate under one writer or order a handoff before another writer starts. Mark cards parallel only when their write scopes are disjoint and neither needs the other's result. Check for cycles and map every spec acceptance criterion to at least one card, including cross-slice checks.

Done when each ready card can be picked up on its own and every blocked card says what unlocks it. Return Markdown drafts in chat or at the requested path; draft IDs are local to the document. Leave queue creation, dispatch, and merging to separate requests.
