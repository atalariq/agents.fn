---
name: card-approve
description: Records explicit human approval for one exact formulated flashcard.
disable-model-invocation: true
---

# Card approve

1. Run only when the workspace owner directly invokes `card-approve` (in Pi:
   `/skill:card-approve`). A router recommendation, staged artifact,
   or generic assent cannot invoke this skill. Read
   `card-candidate/references/card-files.md` from the installed
   `card-candidate` skill.
2. Resolve one `draft.json` in the approved workspace. If several are
   supplied, ask the user to choose one. Validate the draft and compute
   its SHA-256. Show the exact front, answer, source, tags, ID, and hash;
   ask whether to approve that one card and wait. A rejection, revision
   request, or silence leaves it unapproved.
3. After explicit confirmation of that preview, reread and rehash the draft.
   If it changed before the first approval, show the new preview and wait
   for fresh confirmation. If an approval exists for different bytes or
   content, preserve it and stop; a revised approved card needs a fresh ID.
   Otherwise write `approval.json` using the reference format, including
   the user's exact confirmation. Reuse a matching approval as recorded.
4. Reopen the approval and verify its hash and content against the draft.
   Report the approved ID, hash, and receipt path. Approval covers this one
   card; it does not authorize import.
