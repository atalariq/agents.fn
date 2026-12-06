---
name: anki
description: Find the next step from a source note to a human-approved Anki card.
disable-model-invocation: true
---

# Anki

Run only when the user explicitly invokes `anki`. Name one installed skill
or human action and its exit condition, then stop. The user invokes the
skill separately (`/skill:<name>` in Pi). If `flashcard-draft` is unavailable,
report the gap.

No dedicated `card-*` stages are bundled. Use `flashcard-draft` for one card
at a time. Approval must be explicit for that exact front, back, and tags.
A changed card needs fresh approval.

| Current artifact | Next step | Exit condition |
| --- | --- | --- |
| Source note, candidate, or card that needs changes | `flashcard-draft` | One formulated card is shown for approval before the file is written. |
| Formulated card without explicit approval | Human approval | The human approves that exact card; silence and batch approval do not count. |
| Approved card without a draft file | Resume `flashcard-draft` with the exact approved card | The file contains only that card. |
| Approved card with a matching draft file | Human import | The user has the matching file path for manual import. |

The draft file is evidence of preparation only. Report import as unverified.
