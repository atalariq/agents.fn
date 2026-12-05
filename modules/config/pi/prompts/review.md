---
description: Review the current change with the independent reviewer agent
argument-hint: "[scope or paths]"
---
Review ${@:-the current change} with the `reviewer` subagent.

1. Run `git status --short` and `git diff`; add `git diff --staged` when anything is staged.
2. Spawn `Agent` with `subagent_type: "reviewer"` and `run_in_background: false`. Put the diff, or a precise scope plus the files to read, in the prompt.
3. Report the reviewer's findings verbatim: severity, `path:line`, what triggers it, smallest acceptable fix, and the verdict. Do not soften a blocker.
4. If it found nothing, state what it checked and give `verdict: ship`.

Do not edit files in this command.
