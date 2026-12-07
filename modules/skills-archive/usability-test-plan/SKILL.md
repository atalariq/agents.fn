---
name: usability-test-plan
description: Designs usability tasks, scoring criteria, metrics, and a moderator script.
disable-model-invocation: true
license: MIT
---

# Usability test plan

Test whether people can do what the product is for, without being told how.

## Steps

1. **Goals.** Two or three questions this test answers, taken from the research
   plan. One flow per session; a test of five features produces five shallow
   opinions.
2. **Participants.** Five to eight per distinct group finds most large
   problems. Include at least one participant who uses a keyboard only or an
   assistive technology when the flow allows it.
3. **Tasks as scenarios.** A realistic goal in the participant's words, with no
   interface words and no hints. "Your renewal went up by 20%. Find out whether
   you could pay less", not "Click Compare quotes". One scenario per task.
4. **Pass, partial and fail criteria per task.** Write them before the session,
   as observable outcomes: what the screen must show, within what time, after
   how many errors. If the moderator has to interpret, the criterion is not
   finished.
5. **Metrics.** Task success, time on task, errors, one ease question per task
   (1 to 7), and SUS at the end only if a benchmark is needed. Name who records
   them and where.
6. **Script.** Intro and consent, think-aloud practice, tasks in a sensible
   order, post-task questions, wrap up. Neutral prompts only: "What are you
   looking for?", "What would you do next?".
7. **Setup.** Device and browser, prototype links, recording, note template
   with participant IDs, and a pilot run with a colleague before the first
   session.

## Output

The plan with goals, participants, each task with its scenario and its pass,
partial and fail criteria, metrics, and the full moderator script. Note what
the prototype does not cover so a missing state is not scored as a failure by
accident.

Done when the criteria can be applied by someone who did not design the flow,
and two moderators would score the same session the same way.

## Don't

- Don't help, lead or explain during a task.
- Don't decide success after seeing the session; if a criterion changed, record
  that it changed and why.
- Don't run this with the designer as moderator when the participant knows
  them; use a second person.

Adapted from [ux-research-skills](https://github.com/miguelclavel/ux-research-skills)
`usability-test-plan` at commit `6c4b54c4`, MIT © 2026 Miguel Clavel.
