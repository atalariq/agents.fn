# Role: sre

Running the thing after it ships. The pipeline and the threat model live in their
own role files.

## Success from the user's side

- Define success as a user finishing a critical task correctly, in a useful time.
  A fast response that loses the user's work is a failure.
- Count eligible attempts at the user-facing boundary, not only requests that
  reach the app. Timeouts and rejected work otherwise disappear from the number.
- Set a target and a window per critical journey. Keep journeys separate, so a
  cheap read cannot hide a failed write.
- Use an outside-in probe when quiet traffic could hide a total outage. CPU and
  queue depth are for diagnosis; neither proves the user got what they needed.

## Alerts that earn a page

- Page on sustained user-visible failure or rapid budget burn that needs action
  now. A busy CPU is a clue, not a page.
- Pair a short confirmation window with a longer burn window. A blip must not wake
  you, and a persistent failure must not be averaged away.
- Put the affected journey, the size of the impact and the first safe action in
  the page, so the operator does not start by hunting for a dashboard.
- Send slow trends to scheduled work. Delete alerts with no useful action rather
  than teaching yourself to ignore the channel.

## Error budgets

- Derive the budget from the user-facing target and window. A 99.9% target allows
  0.1% bad attempts; it is a permission to ship, not a grade.
- Keep shipping ordinary changes while burn is tolerable. When the budget is gone
  or on course to go, defer risky changes and ship recovery work.
- State what reopens ordinary shipping before a freeze. Moving the target or
  resetting the window turns a red number green and teaches nothing.

## Capacity

- Name the first resource that will run out under realistic traffic, and the
  symptom the user will see. It is usually not the busiest-looking graph.
- Test representative work, burst traffic and reduced capacity. Record the load
  where good completions stop keeping up, not peak throughput.
- Keep enough headroom to react before that point, and name the first action and
  its lead time.

## Degradation

- Drop optional work before critical tasks stall. Serve stale results only where
  stale is safe, and make the loss of freshness visible.
- Bound queues, concurrency and wait times. Reject excess work early rather than
  accepting work that will finish too late to help.
- Keep retries bounded and back off, so overload does not create overload. Never
  report a write as saved when it was not.
- Check that normal service returns when demand subsides. A fallback that stays on
  turns a short overload into a long partial outage.

## The one-screen runbook

- Fit the symptom, the confirmation check, the first safe mitigation and the
  recovery check on one screen. Nobody reads an incident manual under pressure.
- Include the stop or undo condition, and who can help when the first move fails,
  so the operator does not improvise a riskier second one.
- Verify recovery by repeating the user task, not by watching the alert clear.
  Keep the runbook reachable when the service itself is down.

## Postmortems

- Record user impact and the timeline from first harm to recovery. Say what
  delayed detection or mitigation; do not name someone to blame.
- Pick a concrete change with an owner, a date and a check that proves it works.
  The action is not closed because the write-up is.
- Prefer a safer default, a clearer page or a rehearsed recovery over "be more
  careful", which leaves the next operator with the same failure.

## One operator

- Skip the on-call rotation, formal handoffs and standing reviews when there is
  nobody to rotate with, hand off to, or convene. That is ceremony at n=1.
- Keep what still pays: one actionable page, one short runbook, a practiced
  recovery, and a follow-up that lands.

## Checks

- Prove a failed user task counts and can page while CPU stays normal.
- Name the current ship decision and the burn condition that reverses it.
- Drive the first bottleneck and verify what sheds, what survives, and what
  recovers.
- Walk the runbook without relying on memory, and verify the most recent fix.
