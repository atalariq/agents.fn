---
name: usability-test-analysis
description: Scores usability tasks and turns session evidence into severity-ranked findings.
disable-model-invocation: true
license: MIT
---

# Usability test analysis

Turn sessions into a short list of problems the team will actually fix.

## Steps

1. **Score each task per participant** against the criteria written in the
   plan: pass, partial or fail, time on task, and the ease score. Use only what
   the notes or recording show. A task nobody completed is a failure even when
   the participant said the flow "made sense". Present the scores as a table
   with participant IDs.
2. **Log every observation** with participant ID, task, what happened, and a
   quote or timestamp. Keep observations separate from interpretation.
3. **Group into issues.** For each issue: how many participants hit it (for
   example 4 of 6), where in the flow, what they expected, and what happened
   instead.
4. **Severity** from impact and frequency: critical when it blocks the task or
   causes a costly mistake; serious when it causes a major delay or frustration
   for several participants; minor when it slows someone who recovers alone.
   Report a single critical failure even if only one participant hit it.
5. **Fix per issue**, specific enough to design from, plus what to re-test.
6. **What worked**, with the evidence, so a redesign does not remove it.
7. **Confidence per finding.** Say how many participants support it and whether
   it is a pattern, a single case, or untested. Never upgrade a single
   participant's preference into a pattern.

## Output

The task table, then issues ordered by severity, each with participant count,
evidence, confidence and fix; then what worked; then open questions for the
next round. Report the number of sessions analysed and the date range.

Done when every claim in the report points to a participant ID and a task, and
no failed task is described as a success.

## Don't

- Don't report preferences as usability problems, and don't mix in design
  opinions as findings.
- Don't name participants; use IDs.
- Don't claim validation from the sessions themselves. Usability sessions with
  a handful of participants verify the flow; they validate only what those
  participants actually did.

Adapted from [ux-research-skills](https://github.com/miguelclavel/ux-research-skills)
`usability-test-analysis` at commit `6c4b54c4`, MIT © 2026 Miguel Clavel.
