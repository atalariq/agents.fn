---
name: learn
description: Choose the next step for a learning goal or a gap in understanding.
disable-model-invocation: true
---

# Learn

On explicit invocation, match the learner's current goal to one skill. Name
it, state its exit condition, and stop for the learner to invoke it.

| Current goal | Available skill | Exit condition |
| --- | --- | --- |
| Learn a topic through guided practice | `teach-me` | The current practice attempt has feedback, or the learner has chosen to stop. |
| Test recall or application | `quiz-me` | The quiz ends with a diagnosis of strengths and gaps. |
| Explain a concept back in your own words | `feynman` | The learner's explanation holds up, or the remaining gap is named. |

Use a planned P0 route only after confirming its skill is installed. Otherwise
name the missing skill and recommend the listed fallback only if it fits the
learner's goal.

| Current goal | P0 skill | Exit condition | Fallback |
| --- | --- | --- | --- |
| Find a starting level | `placement` | A starting level is backed by observed performance. | `teach-me` for a lesson that calibrates to the learner. |
| Assess a teach-back | `teach-back` | The learner's explanation and remaining gaps are assessed. | `feynman`. |
| Record what the learner demonstrated | `learning-evidence` | The evidence and what it demonstrates are recorded. | None. |
| Return to material due for review | `spaced-review` | Due material is reviewed and its next review is recorded. | `quiz-me` for practice now. |
