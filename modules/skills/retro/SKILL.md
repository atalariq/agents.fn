---
name: retro
description: Records a work item's outcome, evidence, and one improvement for the next run.
disable-model-invocation: true
---

# Retro

Run only when the user explicitly invokes `retro`. Use the work item's
acceptance criteria, delivered artifact, and check output to write a closeout:

- **Outcome:** For each acceptance criterion, say what was met, unmet, or
  unverified. Point to the evidence.
- **Checks:** Name the commands or checks run and their results. Identify any
  required check that did not run.
- **Friction:** Name what was slow or noisy and the observable effect.
  Describe the process without assigning blame.
- **Improvement:** Choose one concrete environment or skill change that
  addresses the friction. Say whether it was made or proposed.

Record the closeout as a note on the existing Aven item by default; leave task
status unchanged. Without an Aven item, use the approved closeout path or
return the closeout in chat. Link an improvement already made within scope;
otherwise record it as a proposal. If saving is blocked, return the draft and
say why.

Done when each criterion has a status and evidence or a named gap, one
improvement is recorded, and the note's Aven ref or file path is reported if
saved.
