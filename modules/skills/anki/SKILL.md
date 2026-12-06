---
name: anki
description: Find the next step from a source note to a human-approved Anki card.
disable-model-invocation: true
---

# Anki

On explicit invocation, identify the current stage and name the next available
skill or human action, with its exit condition. Stop there; the user invokes
each skill separately.

The `card-*` pipeline is planned: candidate → formulate → human approve →
import. Each approval covers one exact card (front, back, and tags). A changed
card needs fresh approval. When recommending `flashcard-draft`, tell the user
to request one card at a time.

| Current artifact | Next step | Exit condition |
| --- | --- | --- |
| Source note, candidate, or card draft that needs changes | `flashcard-draft` | One formulated card is ready for the human to review. |
| Formulated card without explicit approval | Human approval | The human approves that exact card; silence and batch approval do not count. |
| Approved card without a draft file | `flashcard-draft` | The file contains only the approved card. |
| Approved card with a matching draft file | Human import | Hand back the file path for manual import and stop. |

The draft file is evidence of preparation only. Report import as unverified.
