---
description: Draft a pull request from the current branch with test evidence
argument-hint: "[target branch]"
---
Prepare a pull request for the current branch. Target: ${@:-the default branch}.

Summarize the problem, the change, and the user-visible effect. List tests and checks with results. Call out migrations, breaking changes, and anything not tested. Review the diff for secrets and unrelated files.

Draft the PR body. Do not push, open, or merge unless the user explicitly asks.
