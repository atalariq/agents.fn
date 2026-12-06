---
name: anki
description: Routes a source note toward a verified import. Explicit invocation only.
disable-model-invocation: true
---

# Anki

Run only when the user explicitly invokes `anki`. Choose one route from the
current artifact. Check the active harness's installed skills when in doubt:
its visible list may omit manual skills. If the target is unavailable,
report the gap. Otherwise name the skill and its exit condition, then stop
for the user to invoke it (`/skill:<name>` in Pi).

| Current artifact | Next skill | Exit condition |
| --- | --- | --- |
| Source note, no staged candidate | `card-candidate` | Useful, source-backed claims are selected; each staged claim has its own `candidate.md`. |
| Candidate without a draft, or a card needing revision | `card-formulate` | One candidate produces one source-backed `draft.json`. |
| Draft without approval for its exact current content | `card-approve` | The human explicitly approves one exact preview, recorded in `approval.json`. |
| Approved draft without a matching verified import, including an uncertain attempt | `card-import` | One matching note and card are verified in the intended profile and deck; the receipt records the outcome. |

Each approval covers one exact card; revisions need fresh approval. A
prepared import file or an importer message does not verify import. If the
approved draft is missing, ask for it before recommending import. If a
verified receipt matches the draft hash, profile, and deck, report completion
and stop.
