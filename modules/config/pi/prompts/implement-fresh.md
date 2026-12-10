---
description: Write a handoff brief and stop for a fresh implementation session
argument-hint: "[slug]"
---

Write the approved brief to `docs/handoff/${1:-session}.md` with these headings and nothing else: Goal, Decisions taken (with rejected alternatives), Write scope, Done looks like, Proof, Next action.

Use only facts that are already settled in this conversation or the repository. Do not carry the transcript forward. Stop after the file is written, then print the single command that starts the implementation session from that file.
