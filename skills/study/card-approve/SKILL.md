---
name: card-approve
description: Syncs an approved vault AnkiOps deck into Anki and verifies the result.
disable-model-invocation: true
---

# Card approve

Run only when the collection owner directly invokes `card-approve` (in Pi:
`/skill:card-approve`). A router, a note, or a prepared file cannot invoke it.

1. **Resolve the vault and deck.** From the invoked note or vault path, find
   the vault root containing `meta/tools/grimoire-cards` and resolve the
   AnkiOps collection the owner named (default from the converter). Run
   `<vault>/meta/tools/grimoire-cards build --check` from the vault root. Exit
   0 means the deck is current; exit 1 means the vault changed since the deck
   was built: stop and have the owner rebuild with `card` or `build` and review
   before approving. Report the deck path and the note count.

2. **Record the approved set.** Read the deck file and count its notes
   (`<!-- note_type:` comments). Compute a lowercase hex SHA-256 over the exact
   deck bytes. Require an explicit confirmation from the owner for this deck
   path, note count, and hash; a confirmation for an earlier version does not
   carry over. Write the approval record beside the deck file as
   `<deck>.approval-<UTC-timestamp>.json` with the vault path, deck path,
   collection path, note count, deck SHA-256, the owner's confirmation words,
   and an ISO 8601 timestamp with offset.

3. **Check for earlier attempts.** Read existing approval records beside the
   deck and inspect the target collection's AnkiOps state (for example through
   the deck's `note_key`/`gcard-*` tags in AnkiConnect or Browse). If the exact
   set is already present with the approved fields, tags, and deck, record
   `verified already present` and stop without syncing. If an earlier attempt
   left a pending or failed record, reconcile it first. Stop on a conflict
   instead of syncing twice.

4. **Sync the exact approved bytes.** Immediately before writing, recompute the
   deck SHA-256 and confirm it still equals the approved hash; if it differs,
   stop and restart from step 1. Run `ankiops fa` directly in the collection
   directory, not `grimoire-cards sync`, because `sync` would rebuild and could
   included unapproved edits. Anki must be running with the AnkiOps/AnkiConnect
   add-on and the matching active profile. Do not run `ankiops af` here.

5. **Verify, then record.** Read the converter/AnkiOps output: it must report
   the `Files -> Anki` result with no card errors, protected keyless notes, or
   untracked-deck surprises you cannot explain. Run
   `<vault>/meta/tools/grimoire-cards build --check` again after the sync;
   AnkiOps may write `note_key` comments back to the deck, which `build --check`
   must accept with exit 0. Confirm the approved notes in Anki by their
   `note_key`/`gcard-*` tags and fields (via AnkiConnect or Browse); when the
   owner operates Anki, request that evidence instead of assuming it. Append
   one record per attempt with outcome `verified imported`, `verified already
   present`, `failed`, or `unverified` when a required check is missing.

6. **Report.** Name the vault, deck, collection, note count, deck hash, checks
   or gaps, approval record path, and outcome. Tell the owner to review and
   commit the generated `note_key`/deck diff in the collection repository.

## Boundaries

- Cards stay in the vault notes. The deck is derived; syncing writes a
  collection the owner keeps. Never edit the note, the deck, or the approval
  record to make a check pass.
- This skill runs only after explicit owner invocation and confirmation for the
  exact deck hash. Never import through the Anki UI or run `ankiops fa` from a
  model-invocable skill.
- Do not run `grimoire-cards sync` after approval: its rebuild could change the
  deck bytes that were approved. Run `ankiops fa` on the verified deck.
- If the profile, collection, hash, or Anki connection is ambiguous or fails,
  stop rather than guessing.

## Gotchas

- AnkiOps `fa` writes `note_key` comments back into `Grimoire.md`; that is
  expected metadata, not a content edit. Check the outcome with
  `grimoire-cards build --check`, not by comparing raw deck bytes unchanged.
- `build --check` must pass before approval; if it fails, the note or vault
  changed since `card` built the deck.
- Do not run `build` between approval and `ankiops fa`; the approved hash must
  match the exact bytes sent to Anki.
- AnkiOps only manages note types in the collection's `note_types/`; existing
  unmanaged decks stay untouched. Report unexpected protected or untracked
  notes instead of deleting them.
