# Learning workspace

Use the learner's named writable workspace. If none is specified, propose
`~/Grimoire/Learning/` when it exists; otherwise ask for a location. Confirm
the root before the first write. Reuse it when resuming. The workspace lives
outside installed skill directories; don't default to temporary storage.
For a reference in another skill, find that skill by name in the active
harness's skill tree; individual skill directories may be symlinked.

Paths below are relative to that root. Agree on a stable lowercase hyphenated
topic slug before creating a topic. Use UTF-8 Markdown and local `YYYY-MM-DD`
dates; record the learner's time zone and use it for due dates. Use the same
skill IDs across the map, mission, evidence, and review plan.

- `topics/<topic>/placement.md`: Goal, date, skill IDs and prerequisites,
  observed attempts or receipt IDs, inferred levels (`unknown` for untested
  skills), starting skill and first exercise, learner approval.
- `topics/<topic>/mission.md`: Goal, placement reference if available, time
  zone, sources with locators, ordered milestones and completion checks,
  plan approval, current milestone and phase, latest exercise and observed
  attempt, feedback, exact next action, update date.
- `topics/<topic>/evidence.md`: Append-only receipts, each headed
  `## <receipt-id>`, in the format defined by `learning-evidence`.
- `topics/<topic>/review.md`: Time zone, approved policy, and one row per
  skill with its ID, review kind, interval, next due date, reason, and last
  processed receipt ID. Use `none` if there's no receipt and label the
  planned follow-up a baseline probe.
- `cards/`: The file layout is in `card-candidate/references/card-files.md`.

Keep observations (including quoted attempts) separate from assessments.
Record the learner's approval for the placement, mission plan, or review
policy in the corresponding file. Ask before recording learner responses
unless the learner has already authorized that scope. An agreed mission
plan can authorize routine checkpoint updates; an agreed review policy can
authorize routine due-date changes. State which writes are covered when
asking. Without permission, present the proposed change and leave it unsaved.

Read the latest file before updating it. Preserve existing entries and stop
on conflicting edits. Check the saved record before reporting it as saved.
If a legacy learning record is present, use it as source material; leave it
in place unless the learner asks for a migration.
