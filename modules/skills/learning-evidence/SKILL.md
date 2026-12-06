---
name: learning-evidence
description: >-
  Records dated learning evidence, including delayed recall and transfer.
  Use for “record what I demonstrated,” “log this learning evidence,” or
  “does this attempt count as delayed recall or transfer?”
---

# Learning evidence

1. Read `placement/references/workspace.md` from the installed `placement`
   skill for `evidence.md` and write permission. Use an observed response or
   a user-supplied artifact; label self-reports as such. Check the expected
   answer against a traceable source or scoring rubric. If the response
   cannot be checked, mark it unscored. Record unknown conditions explicitly.
2. Classify the attempt:
   - **Immediate:** recall or practice during the lesson or less than
     24 hours after the most recent relevant exposure.
   - **Delayed recall:** unaided retrieval at least 24 hours after the most
     recent relevant lesson, feedback, review, or answer exposure. Record
     the anchor and elapsed time. If the timing or aid is uncertain, mark
     the condition `unknown` rather than counting it as delayed.
   - **Transfer:** independent use of the idea in a materially different
     problem that changes a decision, constraint, or representation.
     State what changed; renamed inputs or replaying a worked example do
     not count. If a transfer also meets delayed-recall conditions, classify
     it as transfer and record the delay. Use `unclassified` when no
     category is supported.
3. With the learner's permission, append one receipt per attempt:

   ```markdown
   ## <unique-receipt-id>
   - Date: <YYYY-MM-DD, local time and zone if known>
   - Skill: <skill-id>
   - Prompt: <exact prompt or artifact locator>
   - Response: <learner's words, artifact locator, or no response>
   - Source: <answer key, reference or rubric with locator; unknown if missing>
   - Conditions: <observed or reported; unaided, aided or unknown;
     exposure anchor and elapsed time if known>
   - Assessment: <immediate, delayed recall, transfer or unclassified;
     pass, partial, miss or unscored>
   - Inference: <what this attempt supports and what remains untested>
   ```

4. Reopen `evidence.md` and verify the new receipt; report its ID and path.
   If it could not be saved, return it as unsaved. Keep retries and their
   aid conditions separate from the original attempt. Never infer
   mastery from one correct answer or from an Anki score. Look for
   repeated independent recall and transfer before reporting durable
   performance, and limit that claim to the skills tested.
