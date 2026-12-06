---
name: learn
description: Choose the next step for a learning goal or a gap in understanding.
disable-model-invocation: true
---

# Learn

Run only when the learner explicitly invokes `learn`. Match the current
goal to one installed skill, name its exit condition, and stop for the
learner to invoke it (`/skill:<name>` in Pi). If a route is unavailable, say so.

| Current goal | Available skill | Exit condition |
| --- | --- | --- |
| Learn a topic through guided practice | `teach-me` | The current practice attempt has feedback, or the learner has chosen to stop. |
| Test recall or application | `quiz-me` | The quiz ends with a diagnosis of strengths and gaps. |
| Explain a concept back in your own words | `feynman` | The learner's explanation holds up, or the remaining gap is named. |

The following routes are planned and not bundled here. Recommend the named
skill only if it is installed separately. Otherwise name the gap and offer
the fallback only if it fits the goal and is installed.

| Current goal | P0 skill | Exit condition | Fallback |
| --- | --- | --- | --- |
| Find a starting level | `placement` | A starting level is backed by observed performance. | `teach-me` for a lesson that calibrates to the learner. |
| Assess a teach-back | `teach-back` | The learner's explanation and remaining gaps are assessed. | `feynman`. |
| Record what the learner demonstrated | `learning-evidence` | The evidence and what it demonstrates are recorded. | None. |
| Return to material due for review | `spaced-review` | Due material is reviewed and its next review is recorded. | `quiz-me` for practice now. |
