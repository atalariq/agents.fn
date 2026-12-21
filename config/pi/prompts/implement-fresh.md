---
description: Write a handoff brief and stop for a fresh implementation session
argument-hint: "[slug]"
---

Write the approved brief to the project's documented private handoff location. If none is documented, return the brief in chat and stop without choosing a path. When the destination is a directory, use `${1:-session}.md` as the file name. Write these headings and nothing else: Goal, Decisions taken (with rejected alternatives), Write scope, Done looks like, Proof, Next action.

Use only facts that are already settled in this conversation or the repository. Do not carry the transcript forward. When the file is saved, stop and print the single command that starts the implementation session from that file.
