---
name: card-formulate
description: >-
  Formulates one source-backed flashcard from a staged candidate. Use for
  “turn this candidate into a card,” “write the front and answer,” or
  “revise this card draft.”
---

# Card formulate

1. Read `card-candidate/references/card-files.md` from the installed
   `card-candidate` skill. Open one `candidate.md` and check the cited
   passage. If more than one candidate is supplied, ask which to use.
2. Write a front that names the necessary context and asks for one fact
   without giving it away. Prefer a useful cue like “when,” “why,” or
   “what changes if” where it still has one answer. Write the shortest
   answer that can be judged correct, with a source locator in its own
   field.
3. Check that the front makes sense without the note and the answer can be
   graded as one fact. If the candidate is compound or unsupported, report
   what needs to change before drafting.
4. With permission to stage it, write and reopen `draft.json`, preserving
   the stable ID and marker tag. Revisions of approved drafts get a new
   ID as documented in the format. Show the front, answer, source, tags,
   and path. Leave approval to a separate `card-approve` invocation.
