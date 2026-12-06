---
name: retro
description: Close a work item with evidence and capture one improvement for the next run.
disable-model-invocation: true
---

# Retro

On explicit invocation, use the work item's acceptance criteria, delivered
artifact, and actual check output. Write a short closeout:

- **Outcome:** For each acceptance criterion, say what was met, unmet, or
  unverified. Point to the evidence.
- **Checks:** Name the commands or checks run and their results. Identify any
  required check that did not run.
- **Friction:** Name what was slow or noisy and the observable effect.
  Describe the process without assigning blame.
- **Improvement:** Choose one concrete environment or skill change that
  addresses the friction. Say whether it was made or proposed.

Record the closeout on the existing Aven item by default. If the improvement
belongs in docs or a skill change, link that path when it is already in scope;
otherwise record the proposal in the note. If no Aven item exists, use a
relevant docs or skill path only within the approved scope. If recording is
blocked, return the draft and say what prevented saving it.

Stop when the evidence, one improvement, and the actual Aven ref or file path
are reported. Keep unmet acceptance criteria visible in the closeout.
