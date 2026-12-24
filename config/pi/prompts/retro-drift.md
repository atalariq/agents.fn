---
description: Audit extensions, skills, prompts, and GLOBAL.md against recent harness release notes (retro drift mode)
---
Run the `retro` skill in **Toolkit and release drift** mode.

Check recent release notes for our installed/pinned harnesses (`pi`, `claude`, `codex`, `opencode`, `agy`, `xmsg`, `rex`) and compare them against `config/agents/GLOBAL.md`, `config/<harness>/`, local extensions, prompts, and `skills/`.

Report only verified contradictions, deprecated flags/hooks, superseded workarounds, or recurring friction in a short read-only proposal table (`Finding | Source release / evidence | Affected path | Smallest fix or removal`). Do not edit or delete files until approved.

$@
