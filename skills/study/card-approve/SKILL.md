---
name: card-approve
description: Imports an approved set of cards into Anki and verifies the result.
disable-model-invocation: true
---

# Card approve

Run only when the collection owner directly invokes `card-approve` (in Pi:
`/skill:card-approve`). A router, a note, or a prepared file cannot invoke it.

1. **Resolve the set.** Name the note, the import block, and the target profile
   and deck. Read the block you are about to import and count its rows. If the
   note changed since the block was produced, stop and have it rebuilt.

2. **Record the approval before importing.** Write an approval record beside the
   import block with the note path, the deck, the row count, a lowercase hex
   SHA-256 over the exact block bytes, the owner's confirmation words, and an
   ISO 8601 timestamp with offset. Require an explicit confirmation for this
   set. A confirmation for an earlier version of the block does not carry over
   once the hash changes.

3. **Check for earlier attempts.** Search the target profile by the identity tag
   for each note. If the collection already holds the exact set, record
   **verified already present** and stop without importing. If an earlier
   attempt left a pending record, reconcile it first. Stop on a conflict rather
   than importing a second copy.

4. **Import.** In **File → Import**, confirm one preview row, the front, back and
   tags mapping, plain-text handling, and the intended deck. Skip existing notes
   by note-type match. Recheck the hash and the exact row count before
   committing. When the owner operates Anki, request the importer result and the
   post-import evidence from them instead of assuming it.

5. **Verify, then record.** In Browse, the identity tag must select exactly the
   expected notes, with the approved front and back text, the approved tags, and
   the intended deck. A pre-import count of zero plus this check verifies the
   import. Label anything the owner reported as their observation.

6. **Report.** Append one record per attempt with the outcome: **verified
   imported**, **verified already present**, **failed**, or **unverified** when a
   required check is missing. Give the note path, deck, row count, checks or
   gaps, and the record path. A prepared file, a row count alone, or "done" is
   not verification.

## Boundaries

- Cards stay in the note. This skill copies them into a collection; it never
  becomes their home.
- Never edit the note, the block, or the approval record to make a check pass.
- Importing writes to a collection the owner keeps. Stop rather than guess when
  the profile, deck, or mapping is ambiguous.

## Gotchas

- The desktop importer is one delivery path, not the only one. When AnkiWeb is
  connected, cards can be sent without the desktop app, which is the path that
  works when the collection is on another machine.
