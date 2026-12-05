---
description: Prepare a commit message and check the staged change
argument-hint: "[scope]"
---
Prepare a commit for ${@:-the current change}.

Inspect `git status`, `git diff`, and the staged files. Run the checks that cover the touched paths. Write a concise commit message: imperative subject, body with why and tests.

Do not commit, amend, rebase, or push unless the user explicitly asks. Flag secrets, generated files, and unrelated changes before staging.
