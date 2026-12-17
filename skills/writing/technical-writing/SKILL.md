---
name: technical-writing
license: MIT, with the layers credited in LICENSE
description: >-
  Writes or reviews documentation for a tired engineer, covering which Diátaxis
  mode a page is and the sentence rules that keep it readable. Use for READMEs,
  how-to guides, reference pages, RFCs, PR descriptions, commit messages, and
  issues. Trigger on "write docs", "review this README", "technical writing",
  "our docs are unclear", "write the PR description", or "fix this commit
  message". Not for editing prose that has no technical subject; use prose-edit
  for that.
---

# Technical writing

Write so a tired engineer understands on the first read. Cut every word that does
no work, use the short word ("use", not "utilize"), and write the real symbol,
file, flag, or command name instead of a description of it.

## Pick the mode first

One document, one mode. Mixing them is why a README teaches, instructs, and
lists at the same time, and does none of them well.

| Mode | Reader's question | Shape |
| --- | --- | --- |
| Tutorial | Can I build it? | Every step produces a visible result, and you say what they should see. Explanation gets one clause and a link. |
| How-to | Can I get this done? | Assume competence. Actions only. Forks allowed. Named by the task. |
| Reference | What is the value? | Describe only. Dry, complete, sure. Mirror the structure of the thing described. |
| Explanation | Why is it like this? | One bounded topic. Decisions, history, constraints, alternatives. Opinion lives here and nowhere else. |

If a page needs two modes, split it and link. The split is cheaper than a reader
guessing which paragraph is which.

## Write sentences to the reader

- Talk to the reader as "you", in the present tense.
- Say who does what. Passive only when the actor is unknown or irrelevant.
- Write instructions as commands, with the condition before the instruction and
  the common case first.
- No buzzwords, no figurative language, no "please", and never "simply", "easy",
  or "quickly" in a procedure.
- Do not pre-announce what the page will do. Start doing it.
- Headings carry the point, in sentence case. One `h1` per page, no skipped
  levels.
- Numbered lists for sequences, bullets for everything else. Introduce the list
  with a complete sentence and keep the items parallel.
- Code in code font, UI elements in bold, serial commas, and no "etc.".

## One statement at a time

- One instruction per sentence. One thought per sentence everywhere else.
- Split an instruction past about 20 words and any other sentence past about 25.
- Put the warning or the condition before the step it guards.
- Keep "the" and "a". Write whole sentences, and spell out arrows and
  abbreviations.
- One word per action. Call each thing by one name, everywhere.

## Leave no sentence open to two readings

- Keep "only" and "not" beside the word they change.
- Break up long noun strings.
- Make every "it", "they", and "this" point at one obvious thing. Never let
  "this" or "which" point at a whole clause.
- Do not drop "that" or other small words that show structure.
- Repeat the article in a series when it prevents a misread, and say which parts
  "and" or "or" joins.
- Use periods, not semicolons or dashes. No slashes, no "(s)", and no parentheses
  holding a second sentence.
- Skip idioms, colloquialisms, Latin abbreviations, and metaphors.

## PR descriptions, issues, and commit messages

These are writing too. Every rule above applies except the Diátaxis modes.

- A PR body is a briefing readable in under a minute: what changed, why, what a
  reviewer should read first, and what risk they are accepting.
- Do not paste logs, SHA lists, or metric tables into the body. Link them.
- A commit message says why in the body, not what the diff already shows.
- An issue states the observed behavior, the expected behavior, and the smallest
  reproduction. A wish list with no reproduction is a discussion, not an issue.

## Gotchas

- A rule that makes a sentence worse is the rule's fault. Fix the sentence
  another way or leave it alone.
- Product UI strings are not documentation. They follow the product's copy
  guidelines.
- Prose polish is not optional on a doc. Run `prose-edit` before shipping one;
  its references hold the slop catalog, and this skill holds the structure.
  A document that is well structured and full of tells is still a document
  nobody trusts.
- Every count, tree, or version claim must be true at the commit that lands it.
  Include the command that regenerates it.
