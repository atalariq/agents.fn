---
name: retro
description: Records a work item's outcome and evidence, summarizes a date range, or audits toolkit and release drift across harnesses.
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
disable-model-invocation: true
---

# Retro

Run only when the user explicitly invokes `retro`. Three modes, chosen by what
the user asks for.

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

## Toolkit and release drift

When the user asks to audit the agent toolkit against recent harness releases
or recurring session friction (works on any harness: Pi, Claude Code, Codex,
OpenCode, or AGY):

1. **Gather real versions and release notes.** Check installed/pinned harness
   versions (`pi`, `claude`, `codex`, `opencode`, `agy`, `xmsg`, `rex`) and
   read their recent release notes or changelogs (plus recent local friction
   notes if available). Cite the exact release version or commit for every
   claim; mark unavailable release notes as unknown instead of guessing.
2. **Audit the active toolkit.** Inspect `config/agents/GLOBAL.md`, harness
   configs (`config/<harness>/`), local extensions, prompts, and `skills/` for:
   - Contradictions with newer harness behavior or defaults.
   - Deprecated flags, hooks, settings keys, or broken workarounds.
   - Local extensions or rules now superseded by built-in harness features.
   - Recurring friction patterns observed across recent sessions.
3. **Report read-only proposals.** Return a short table with columns:
   `Finding | Source release / evidence | Affected path | Smallest fix or removal`.
   Never silently delete capabilities, change dependencies, or rewrite rules
   without maintainer approval.

## Gotchas

- Do not infer why a change was made from the diff; report what changed and
  leave motive unknown.
- An improvement with no evidence of recurrence is noise; record none and say
  why.
- This skill leaves task status unchanged and does not accept or reject work.
