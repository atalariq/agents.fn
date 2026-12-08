---
name: teach
description: >-
  Teaches a skill through resumable missions with instruction, practice, and
  feedback. Use for “teach me,” “start a lesson,” or “resume my learning
  mission” when the learner wants guided practice.
---

# Teach

1. Read `placement/references/workspace.md` from the installed `placement`
   skill for paths and approval rules. Load the topic's `mission.md` and
   placement, if present. Resume its recorded next action. If there's a
   pending exercise, show that exercise without giving away the answer.
2. For a new mission, define an observable goal and order the milestones by
   prerequisite. Give each milestone a practice task and a visible
   completion check. Use the placement starting point or ask one short
   starting question and wait for the answer. Confirm the plan and checkpoint
   writes with the learner; verify the saved plan before treating it as
   resumable.
3. Run one milestone at a time:
   - **Knowledge:** Teach the next idea with one worked example and a
     traceable source. Separate what the source supports from assumptions
     or interpretations.
   - **Practice:** Offer a new task at the learner's current frontier. State
     what a successful attempt needs to show, then wait for the attempt.
   - **Feedback:** Identify what the attempt demonstrates, name the gap, and
     give the smallest correction that supports a retry. Increase difficulty
     only when the completion check is met; a coached success is practice.
4. Checkpoint after setting an exercise or giving feedback, including when
   the learner pauses. Set phase to `knowledge`, `awaiting-attempt`,
   `feedback`, or `complete`; save and verify the exact next instruction.
   Use `complete` only after every milestone's check is met. At a pause or
   completion, report the mission path and anything untested. If the
   checkpoint is unsaved, give the exact resume point in the reply.
