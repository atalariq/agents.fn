---
name: card
description: >-
  Converts a note's flashcard block into the vault's AnkiOps deck through the
  local grimoire-cards converter. Use for "buat kartu dari note ini", "make
  cards from this note", "sync cards from this note", or after a note's Q/A or
  cloze pairs are filled in. Refuses pairs whose answer is still empty and does
  not write to Anki.
---

# Card

Read a note's flashcard block and update the vault's derived AnkiOps deck with
its local converter. Keep the card count small and the cards honest.

1. **Resolve the note and vault.** Take the named note path. Walk up from it to
   the nearest directory containing `meta/tools/grimoire-cards`; that is the
   vault root. If the note has no flashcard heading, stop. If the vault has no
   converter, stop and say so: there is no tab-separated fallback.
2. **Read the block.** Find `## Flashcards` or `## 🃏 Flashcards`. Take the
   `- **Q:** ... **A:** ...` bullets, or the `Q:` / `A:` blocks plus `### Cloze`
   bullets with `{{c1::...}}` deletions. Check each card against the rules: one
   fact per card, the question answerable without the surrounding note, the
   answer short enough to say aloud in one breath, no empty `A:`, no answer that
   repeats the question, no duplicate front. Split or refuse bad cards in the
   report; do not edit the note.
3. **Build the deck.** Run `<vault>/meta/tools/grimoire-cards build` from the
   vault root. The converter handles both block styles, matches existing AnkiOps
   notes by `gcard-*` tag and content, preserves `note_key` comments, skips
   empty answers, holds an existing card while its source answer is unfinished,
   and removes managed cards whose source line disappeared. If the owner named
   a non-default collection, pass `--collection PATH` before `build`. Follow
   `references/grimoire-cards.md` for the converter contract.
4. **Hand off.** Name the deck path from the converter output, the note count,
   and the added/updated/unchanged/held/skipped counts. Report the skipped or
   held cards that belong to this note and why. Do not run `sync`, do not run
   `ankiops fa`, do not commit the deck, and do not claim the cards reached
   Anki. The next action is the owner reviewing the deck diff and invoking
   `card-approve` for the sync.

## Boundaries

- The note is the content source of truth. `Grimoire.md` is a derived AnkiOps
  deck; never hand-edit its `note_key`, `note_type`, or `gcard-*` tags.
- Do not write to the Anki collection from this skill. `sync`/`ankiops fa`
  changes the collection and belongs to `card-approve` or the owner.
- One writer per card. If the note changed since you read it, re-read it.
- A card the learner did not write the answer for is not a card; it is a
  question. Leave it and report it.

## Output

- Deck path and the converter's note/count summary.
- Cards refused for this note, with the reason (empty answer, malformed cloze,
  duplicate, too long, or restating the question).
- The next action: review the deck diff, then `card-approve` to sync.

## Gotchas

- A `Q:` with an empty `A:` is skipped by the converter; an already-synced card
  is held with its previous content. Never fill the answer on the learner's
  behalf.
- The converter writes only the Markdown deck. It does not contact Anki.
- `build` regenerates the whole vault's deck; report only this note's refusals
  plus the converter's totals, not every skipped scaffold in the vault.
- `gcard-*` is an internal identity tag. Do not remove it to "clean up" tags;
  the converter uses it to keep the Anki note key across edits and insertions.
- A cloze bullet without a complete `{{cN::...}}` deletion is refused; fix the
  source note or leave it out.
