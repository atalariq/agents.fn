---
description: Run the repository's authoritative checks and report evidence
argument-hint: "[paths or scope]"
---
Run the authoritative checks for ${@:-the current change}. Read `AGENTS.md`, `README`, and the project manifest for the documented commands. Run format, lint, typecheck, test, and build in the order the project defines.

Do not edit files unless a failing check needs a minimal fix and the user asked for it. Report the exact command, exit code, and relevant output. If a check cannot run, say why. Never claim a check passed without output.
