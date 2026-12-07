---
name: learn
description: Routes a learning goal to one next skill. Explicit learner invocation only.
disable-model-invocation: true
---

# Learn

Run only when the learner explicitly invokes `learn`. Match the current goal
to one route; ask one question if the goal is unclear. Check the active
harness's installed skills when in doubt: its visible list may omit manual
skills. If the target is unavailable, report the gap. Otherwise name the
skill and its exit condition, then stop for the learner to invoke it
(`/skill:<name>` in Pi).

| Current goal | Next skill | Exit condition |
| --- | --- | --- |
| Find a starting level | `placement` | Observed attempts support a proposed skill map and first exercise; approval and save status are clear. |
| Start or resume guided learning | `teach` | The learner has one exercise to attempt, feedback on an attempt, or a saved resume point. |
| Test recall or application | `quiz` | The quiz ends with observed strengths, gaps, and one practice task. |
| Assess an explanation in the learner's own words | `teach-back` | Accuracy, completeness, and remaining gaps are reported. |
| Record what the learner demonstrated | `learning-evidence` | A dated receipt separates the attempt from what it supports. |
| See, schedule, or run due reviews | `spaced-review` | Due dates are reported; any requested review ends with evidence and the next due date or a named gap. |
