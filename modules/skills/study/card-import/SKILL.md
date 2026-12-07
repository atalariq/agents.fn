---
name: card-import
description: Imports one approved card into Anki and verifies the result.
disable-model-invocation: true
---

# Card import

1. Run only when the collection owner directly invokes `card-import` (in Pi:
   `/skill:card-import`). A router, approval, or prepared file cannot
   invoke it. Resolve one card ID, the user's target profile and deck,
   and access to Anki for verification. Read
   `card-candidate/references/card-files.md` from the installed
   `card-candidate` skill.
2. Read `approval.json`, `draft.json`, and any `import-receipt.md`. Require
   the recorded confirmation for this ID, a matching SHA-256 over the
   current draft bytes, and exact equality with `approved_content`. Stop
   on missing or changed data, or if a pending or verified attempt names
   another destination. Build and validate `import.txt` from the approval.
3. Search the target profile in Browse for the marker tag. Record the
   matching note and card counts, fields, tags, and deck. If the user
   operates Anki, get that evidence before handing off the import.
   Reconcile any pending attempt that may have created a mis-mapped note.
   If the collection already matches step 5, record **verified already
   present** without importing. Stop on conflicting matches or if an
   earlier verified import is now missing.
4. Record a pending attempt before importing or handing the action to the
   user. In **File → Import**, confirm one preview row, Front/Back/Tags
   mapping, plain-text handling, and the intended deck. Use a Basic note
   type with one card template and no conflicting deck override. Skip
   existing notes using note-type match scope. Recheck the approval and
   exact row before committing. If the user operates Anki, request the
   importer result and post-import Browse evidence.
5. Verify in Browse in the target profile. The marker must identify exactly
   one note and one card, with the approved Front and Back text (including
   the source), the exact tag set, and the intended deck. A pre-import
   count of zero notes and cards plus this check verifies one new card if
   any importer output is consistent. Label user-provided evidence as such.
6. Append and reopen the receipt for each collection check or import
   attempt. Use **verified imported** only with the before-and-after evidence,
   **failed** for an observed error or mismatch, and **unverified** if a
   required check is missing. Report the ID, outcome, checks or gaps, and
   receipt path. A prepared file, count alone, or “done” is not verification.
