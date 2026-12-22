---
name: architect
description: >-
  Designs system boundaries and records the choice in an architecture
  decision record (ADR). Use for "architect this," "write an ADR," or
  decisions about interfaces, state ownership, or where behavior belongs.
---

# Architect

1. **Ground the decision.** Name the architectural question and trace the
   affected entry points, interfaces, dependencies, and state owners in the
   current system. Cite the paths, requirements, or upstream constraints
   that matter. Identify the constraints that would rule out an option.
2. **Compare viable shapes.** Include the current design or a removal/reuse
   option where it could meet the need. For each option, say where behavior
   and state would live, what callers would have to know, and what changes
   for compatibility, operations, or recovery. Recommend the smallest
   option that satisfies the constraints. Name material unknowns, who can
   resolve them, and any decisions that need maintainer approval. If two genuinely
   different mechanisms remain too sketchy to compare and reversal would be
   costly, have authorized independent reviewers develop proposals from the
   same brief and criteria without seeing each other's work. Compare the
   mechanisms against those criteria. If fewer than two usable proposals come
   back, call the comparison incomplete; if proof or a maintainer choice is still
   missing, leave it unresolved. A sketch does not prove runtime behavior.
3. **Record the decision.** Use the repository's Markdown ADR format or
   these headings: **Context**, **Forces**, **Options**, **Decision**,
   **Consequences**, and **Rejected alternatives**. Give each rejection a
   concrete reason tied to a constraint or trade-off. Mark the ADR
   **Proposed** until the maintainer accepts it or delegates the decision.
4. **Hand off the ADR.** Save it at the requested or documented ADR path;
   otherwise return it in chat. Check that each affected interface and
   state owner has a specified change, a decision to keep it, or a named
   blocker. Suggest `to-spec` if behavior and acceptance still need
   definition. Stop at the ADR.

## Gotchas

- A diagram or ADR that names no rejected alternative is not a decision; tie
  each rejection to a constraint or trade-off.
- Do not mark an ADR accepted on the maintainer's behalf; leave it Proposed
  until they accept or delegate it.
- A sketch does not prove runtime behavior; name the unknown and who can
  resolve it.
