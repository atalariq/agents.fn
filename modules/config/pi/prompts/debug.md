---
description: Reproduce a failure, find the root cause, and add a regression check
argument-hint: "<failure>"
---
Debug ${@:-the failure}.

Reproduce it with the smallest command and capture the exact error and environment. Form one hypothesis, test it, and repeat. Fix the root cause in shared code, not the symptom at one caller. Add a regression test or a self-check for non-trivial logic.

Report the reproduction, root cause, fix, and checks. Do not refactor unrelated code.
