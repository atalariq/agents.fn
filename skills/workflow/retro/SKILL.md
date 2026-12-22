---
name: retro
description: Records a work item's outcome and evidence, and recommends a next-run improvement when warranted.
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
disable-model-invocation: true
---

# Retro

Run only when the user explicitly invokes `retro`. Two modes, chosen by what the
user asks for.

## One work item

Use the work item's
acceptance criteria, delivered artifact, and check output to write a closeout:

- **Outcome:** For each acceptance criterion, say what was met, unmet, or
  unverified. Point to the evidence.
- **Checks:** Name the commands or checks run and their results. Identify any
  required check that did not run.
- **Friction:** Name what was slow or noisy and the observable effect.
  Describe the process without assigning blame.
- **Improvement:** If there is no evidence the problem could recur, or existing
  code, checks, or guidance already prevent it, record no improvement and say
  why. Otherwise name one concrete environment or skill change that addresses
  the friction, cite the evidence, and say whether it was made or proposed.

Use the explicitly selected project task, approved closeout path, or return the
closeout in chat. Leave task status unchanged. Link an improvement already made within scope;
otherwise record it as a proposal. If saving is blocked, return the draft and
say why.

Done when each criterion has a status and evidence or a named gap, the
improvement or reason for none is recorded, and the note's task ref or file
path is reported if saved.

## A date range

When the user asks what got done over a period, read the commits they authored
in that window and report a short status update. Resolve the window into
concrete dates first and include the real range in the output.

- Exclude merges and uncommitted changes. Read `git log` for the user's own
  email, not for the branch.
- Lead with the substantial behavior or architecture changes. Omit formatting,
  import churn, and minor renames.
- Describe what changed functionally. Do not infer why, and do not credit work
  the user did not author.
- Keep it to one short paragraph plus at most five bullets.

This mode produces a status update, not a closeout: it does not decide whether
anything was accepted, and it leaves task status alone.

## Gotchas

- Do not infer why a change was made from the diff; report what changed and
  leave motive unknown.
- An improvement with no evidence of recurrence is noise; record none and say
  why.
- This skill leaves task status unchanged and does not accept or reject work.
