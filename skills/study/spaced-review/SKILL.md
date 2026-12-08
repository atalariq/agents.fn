---
name: spaced-review
description: >-
  Schedules and runs due reviews from learning receipts. Use for “what's
  due for review,” “review my due material,” or “schedule my next review.”
---

# Spaced review

1. Read `placement/references/workspace.md` for the workspace paths and
   `learning-evidence/SKILL.md` for receipt fields and evidence criteria.
   Find both through the installed skill locations. Read the topic's
   `evidence.md` and `review.md`. Apply the agreed policy; propose the
   default below if none exists and confirm it before saving dates.
2. Start from the saved row for each skill. Process receipts once in file
   order, starting after the last processed ID. Reconcile a saved ID that
   no longer exists before writing. For a new row or an ID of `none`, use
   the first eligible receipt as its starting point; offer a starting check
   if none qualifies. List due and overdue skills by earliest local due date.
   If the learner only asks what's due, report the dates without writing.
3. When the learner asks to review, present one prompt and wait for an
   unaided answer before showing feedback. Use recall without cues or a
   materially new case for transfer. Record the attempt, including aid
   and delay, in `evidence.md` with permission before updating its due date.
   If permission is absent, give feedback and leave the due date unchanged.
   Rotate in transfer checks for skills backed only by recall.
4. Apply the first matching rule using the last recorded interval:

   | Receipt outcome | Next interval |
   | --- | --- |
   | Skipped, self-report only, unscored, or unknown date or aid | Unchanged |
   | First eligible attempt, or a miss | 1 day |
   | Partial or aided result | One step shorter (minimum 1 day) |
   | Unaided pass on delayed recall or transfer | One step longer (max 30) |
   | Other unaided pass on an existing schedule | Unchanged |

   Steps are **1, 3, 7, 14, 30 calendar days**. Recalculate from the
   receipt's local date after an eligible attempt, even when the interval
   stays the same. A skipped review leaves the old date overdue. After
   corrective feedback, wait at least 24 hours from that exposure before
   calling a later check delayed recall.
5. Save the interval, date, reason, and last processed receipt ID in
   `review.md`, including when a new receipt leaves the date unchanged. Verify
   the saved row and report the next date or what remains unscheduled.
   This is a file-based review policy; it neither runs an FSRS engine nor
   treats Anki grades as learning receipts.
