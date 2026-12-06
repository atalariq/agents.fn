---
name: deliver
description: Prepares a release checklist and exact owner commands. Explicit owner invocation only.
disable-model-invocation: true
---

# Deliver

Run only when the owner explicitly invokes this skill. Invocation authorizes
preparation only. A green check or review is evidence, not approval.

1. Identify the release candidate, target, and base using the repository
   instructions and release runbook. Record the base SHA and candidate SHA.
   Flag dirty or untracked files that would make the release differ from that
    candidate. If the base, candidate, artifact, or destination changes,
    refresh the affected evidence and mark prior approval stale.
2. Assemble the release checklist:
   - **Scope:** repository, branch, base SHA, candidate SHA, destination.
   - **Evidence:** build commands and outputs, QA results tied to acceptance
     criteria, review findings and their disposition. List gaps and blockers;
     evidence from a different revision does not clear the candidate.
   - **Artifacts:** paths or immutable IDs for the outputs to release.
   - **Rollback:** conditions that trigger it, last known good version, exact
     recovery commands, and a check that confirms recovery. Flag irreversible
     steps or an unavailable rollback.
3. Record local `main` integration status if relevant. Local integration
   happens after checks, under repository rules and outside this skill.
   Push, remote merge, activation, and deploy require explicit owner approval
   for the exact candidate and destination. The owner executes them.

Give the owner the exact ordered command list from the repository's workflow,
including the working directory, target, and expected outcome. Mark commands
pending if approval is absent or stale and report any remaining blocker. If a
command cannot be determined, name the missing input rather than guessing.
Stop at the checklist; do not execute release or rollback commands.
