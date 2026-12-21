# Grimoire cards converter

Each vault carries its converter at `meta/tools/grimoire-cards`. It is
stdlib-only Python and only needs the vault directory; it is the supported
path from note flashcards to the AnkiOps deck. Do not fall back to a
tab-separated Anki import.

## Commands

Run from the vault root, or run the launcher by path and pass `--vault PATH`
before the subcommand:

```sh
meta/tools/grimoire-cards list
meta/tools/grimoire-cards build
meta/tools/grimoire-cards build --dry-run
meta/tools/grimoire-cards build --check
meta/tools/grimoire-cards sync
```

- `list` shows each source file with ready and skipped counts; it changes
  nothing.
- `build` regenerates the AnkiOps deck file (the vault's configured collection,
  overridable with `--collection PATH` before `build`). It writes only Markdown;
  it never contacts Anki.
- `--dry-run` reports the change without writing; `--check` exits 1 when the
  deck bytes differ from the vault conversion, 0 when they match.
- `sync` runs `build` and then `ankiops fa`; only `card-approve` or the owner
  runs it.

## Accepted flashcard sources

- `## Flashcards` with `- **Q:** Question **A:** Answer` bullets maps to
  `Basic Modern` (`Front` / `Back`).
- `## 🃏 Flashcards` with `Q:` and `A:` blocks maps to `Basic Modern`, and
  `### Cloze` bullets containing `{{c1::...}}` map to `Cloze Modern` (`Text`).
- Empty `A:` values and malformed cloze bullets are skipped. If a previously
  built card loses its answer, the existing deck note is held with its previous
  content so the Anki card and its review history survive an unfinished edit.

## Identity and ownership

- AnkiOps owns `<!-- note_key: ... -->` and `<!-- note_type: ... -->`
  comments. The converter preserves `note_key` and uses the internal
  `gcard-<hash>` tag to match cards across edits, insertions, and source
  renames; content matching adopts notes from older decks without the tag.
- Deleting a source card removes its managed deck note, so the next sync
  deletes the Anki note. Manual notes in the deck without a `gcard-*` tag are
  kept untouched.
- Do not hand-edit the deck to change content. Edit the vault note, run `build`,
  review the deck diff, and let the owner sync. If a card was edited in the
  Anki UI, run `ankiops af` and port the change back to its vault note before
  running `build` again.
- `build` is safe for `card`; `sync` and `ankiops fa` write the collection and
  belong to the manual `card-approve` path.
