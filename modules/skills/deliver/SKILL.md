---
name: deliver
description: Prepares the release checklist and hands off exact commands for owner approval and execution.
disable-model-invocation: true
---

# Deliver

Run only when the owner explicitly invokes this skill. Invocation authorizes
preparation only. A green check or review is evidence, not approval.

1. Identify the release candidate, target, and base using the repository
   instructions and release runbook. Record the base SHA and candidate SHA.
   Flag dirty or untracked files that would make the release differ from that
   candidate. If the base, candidate, or artifact changes, recheck the
   affected evidence and obtain fresh approval.
2. Assemble the release checklist:
   - **Scope:** repository, branch, base SHA, candidate SHA, destination.
   - **Evidence:** build commands and outputs, QA results tied to acceptance
     criteria, review findings and their disposition. List gaps and blockers;
     evidence from a different revision does not clear the candidate.
   - **Artifacts:** paths or immutable IDs for the outputs to release.
   - **Rollback:** conditions that trigger it, last known good version, exact
     recovery commands, and a check that confirms recovery. Flag irreversible
     steps or an unavailable rollback.
3. Put push, merge, activation, and deploy behind explicit owner approval
   for this candidate and destination. Verified local `main` integration
   follows repository rules and does not authorize publication. Do not
   push, merge, activate, or deploy from this skill, even after approval.

Give the owner the exact ordered command list from the repository's workflow,
including the working directory, target, and expected outcome. If approval
is absent, stop there and mark the commands pending approval. If a command
cannot be determined, name the missing input rather than guessing.
