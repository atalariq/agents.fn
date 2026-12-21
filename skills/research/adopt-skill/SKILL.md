---
name: adopt-skill
compatibility: Needs this repository checked out, because it compares against its own skill tree and scripts.
description: >-
  Compares an external skill against this library and decides what, if anything,
  to take from it. Use for "should we adopt this skill", "compare this skill with
  ours", "is this trending skill better", "cek skill baru ini", or when a
  repository, plugin, or `/skills` listing is offered as an improvement. Ends
  with an adoption, a fold-in into an existing skill, or a recorded rejection.
---

# Adopt a skill

A trending skill is a claim, not an improvement. This decides between three
outcomes: build a new skill, fold the good part into one that exists, or reject
it and say why. Rejecting is the common answer, so make it cheap to reach and
hard to skip.

## 1. Read the candidate, not the pitch

Open the `SKILL.md`. Then open its `references/`, `scripts/`, and `evals/` if it
has them, and its `LICENSE`. A README describes what the author hoped; the file
shows what the model will actually read.

Record: the upstream repository, the file path, the license, and what its
description promises. If the license is missing or forbids reuse, the comparison
is over: report it and stop.

## 2. Map it against this library

For each capability the candidate claims, find the nearest skill here and decide:

- **Covered** — an existing skill already does this. Quote the step or rule that
  covers it. This is the most common result.
- **Partial** — the existing skill does the job but misses a rule worth having.
- **Missing** — nothing here does it.

Run `python3 scripts/audit-skills.py` and read the two group tables in
`docs/reference.md` before answering. Do the mapping from what exists, not from
memory of what exists.

## 3. Decide

| Outcome | When | Cost |
| --- | --- | --- |
| Fold in | Partial: one rule, one gotcha, one reference file | Edits an existing trigger; no new entry point |
| New skill | Missing, and the job is distinct enough that folding would create a mode branch | One more thing to choose between, forever |
| Reject | Covered, or the license forbids it, or it needs a tool the maintainer will not install | Nothing now, and a record of why |

Prefer folding. Every new skill is a description competing for selection, and
this library was cut from 38 to 32 for that reason.

## 4. Pitch before you write

Present the candidate as a card and wait for the maintainer's decision. Three lines:
what it does, which existing skill it attaches to, and what it would replace or
duplicate. A pitch that cannot name the neighbour is not ready.

The answer is often "pass". A rejection is cheap; a skill the maintainer did not
choose is a permanent description competing for selection. Write nothing until
the pitch is accepted.

## 5. Apply, if adopting

1. Write the result with `writing-skills`. A new skill must stand alone: no
   path into another skill's directory, because each is uploaded on its own.
2. For a new skill, register its slug in `skills.sh.json` and the group table
   in `docs/reference.md`.
3. Credit and license:
   - Vendored or copied material: ship its license file beside the skill, add
     a row to `THIRD_PARTY_NOTICES.md`, and credit it in `README.md` when the
     terms ask.
   - A rule folded into an existing skill: no new slug and no separate license
     file; credit it in both `THIRD_PARTY_NOTICES.md` and `README.md`.
4. Run `python3 scripts/check-skills.py`. It rejects frontmatter that Pi would
   silently drop, an unresolvable reference, and a manifest that disagrees with
   the tree.
5. Record the decision: what was taken, what was rejected, and the evidence.
   A decision without the rejected alternative is not a decision.

## Gotchas

- A two-line skill is a reference note. Fold it in as a step, as `grilling` did
  with "say the goal back".
- Two skills for one trigger is the failure this library exists to avoid. If the
  candidate and an existing skill would both fire on the same prompt, one of
  them has to lose, and it is usually the new one.
- A candidate that needs a tool the maintainer will not install is not adoptable,
  however good the idea. Take the idea, leave the dependency.
- Copying the body wholesale imports its assumptions and its maintenance. Take
  the rule, write the trigger for this library.
- A star count is evidence that people found it interesting, not that it works.
  Read the file.

## Output

- The candidate, its source, and its license.
- The mapping: each claim marked covered, partial, or missing, with the skill
  that covers it.
- The pitch: what it does, where it attaches, what it replaces.
- After the decision: the files touched, the checks that ran, and the rejected
  alternative.
