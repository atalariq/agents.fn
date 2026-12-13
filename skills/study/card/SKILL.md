---
name: card
description: >-
  Turns the flashcard block of an existing note into an Anki-ready text import.
  Use for "buat kartu dari note ini", "make cards from this note", or after a
  note's `Q:`/`A:` pairs are filled in. Refuses pairs whose answer is still
  empty.
---

# Card

Read a note's `## 🃏 Flashcards` block and emit Anki's tab-separated import text.
Keep the card count small and the cards honest.

1. **Read the note.** Take the `Q:` lines and their `A:` lines from the flashcard
   block. Use the source locator already in the note. If a `Q:` has no `A:`, stop
   on that pair and report it: the learner has not answered yet, and a card made
   from an unanswered prompt teaches nothing.
2. **Check each card against the rules.** One fact per card. The question must
   be answerable without the surrounding note. The answer must be short enough to
   say aloud in one breath; if it is longer, split it. Drop a card whose answer
   repeats the question.
3. **Emit the import text.** Follow `references/anki-text.md`. One row per card,
   with the note's tag. Print the block in chat and also write it to a file when
   a writable directory exists; when neither is possible, print it and say it is
   unsaved.
4. **Hand off.** Name the row count and the deck the rows are meant for. Do not
   import, do not claim the cards reached the collection, and do not touch the
   note.

## Boundaries

- The note is the source of truth. Never copy cards into a second store.
- One writer per card. If the note changed since you read it, re-read it.
- A card the learner did not write the answer for is not a card; it is a
  question. Leave it.

## Output

- The import block, or the file path when written.
- How many rows, which ones were refused and why.
- The next action: import it, or answer the empty `A:` lines first.

## Gotchas

- A `Q:` with an empty `A:` is a question, not a card. Refuse it and name it.
- The note is the source of truth. Copying cards into a second store creates two
  answers to one question, and the stale one wins.
