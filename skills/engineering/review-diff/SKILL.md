---
name: review-diff
description: Reviews a local patch against its base and plan, or audits a local checkout, and reports severity-ranked findings. Use for "review this diff", "review this branch against main", "audit this codebase", "review the whole repo", "what can I delete", or a read-only review of staged or local changes. Not for researching an external repository or deciding whether to adopt one.
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
---

# Review diff

1. **Establish the boundary.** For a whole-repo audit, follow [repo
   audit](references/repo-audit.md) and stop there; the patch steps below and
   the release assessment do not apply. Otherwise use the
   requested starting point if supplied, or the merge base with the PR or
   documented target for a branch review, or HEAD for an uncommitted-only
   review. Record the base SHA and the
   reviewed head or working state. Read the diff against that base, or state
   why it cannot be resolved. For worktree changes, inspect staged and unstaged
   changes separately so they cannot cancel, and read in-scope untracked files.
   Read the diff and the files; do not read the conversation that produced them.
2. **Check the plan.** Read the plan's goal, write scope, decisions, and proof.
   Check that the diff does what the plan says, stays inside the write scope,
   and does not revive a rejected alternative. Check that the proof actually
   exercises the changed behavior.
3. **Check the code.** Read the changed hunks and enough surrounding code and
   callers to verify each concern:
   - Correctness and regressions: broken contracts, existing data, error
     handling, partial failure, retries.
   - Security: trust boundaries, permissions, exposure of sensitive data.
     Cite affected paths without quoting secrets.
   - Tests: missing coverage for changed behavior, or checks that pass without
     exercising the affected path.
   - Diff noise: unrelated changes, dead code, redundant guards, comments that
     repeat the code. Keep comments that explain a real constraint.
   - Lean: dead code, unused options, speculative features, an abstraction with
     one implementation, a dependency doing what the standard library or
     platform already does, near-copies that must change together. Every
     finding needs a concrete case; style taste is not one. A `shortcut:`
     comment that names its limit is a decision, not a finding, only while it
     still meets the approved contract and expected load. Report correctness,
     security, accessibility, and evidence gaps regardless.
4. **Report.** Leave files, the index, and history untouched. Report findings
   highest severity first: **severity, `path:line`**, triggering condition,
   impact, and smallest fix. Lead with findings and omit praise. Add two lists
   the diff cannot produce about itself: **Missing** (behavior, caller, or check
   the change does not cover, with the case that would expose it) and **Brought
   from outside** (every fact you had to supply from the repository or your own
   judgment). If there are none, say so and name the scope and any verification
   limits.

## Independent release assessment

After verification, use one independent reviewer when the brief requires it,
the maintainer asks for it, or the change puts a public contract, shared state, or
a consequential migration at risk. Delegation and the model route must already
be authorized. If a required independent pass cannot run, report it as missing;
do not count self-review as a substitute.

- Give a fresh, read-only reviewer the approved brief, the exact base and
  candidate, the complete diff or an accessible copy (including in-scope
  untracked files), and check evidence tied to that candidate. Leave out the
  builder's transcript, rationale not in the approved artifacts, and verdict.
- Prefer a verified different model family. Report the model and family that
  actually ran if known, or say what could not be verified. A fresh context on
  the same model is not a cross-family review.
- Recheck material findings against the reviewed candidate. Distinguish
  supported, refuted, and unresolved findings; silence, agreement, or a failed
  reviewer does not settle a concern. On a revision after fixes, review the
  fix diff and affected behavior; carry forward evidence only where it still
  applies.
- The coordinator writes the release assessment from the verified findings and
  check evidence, regardless of the reviewer's report format. A reviewer label
  such as `verdict: ship` is an opinion, not authority or the final assessment.
  Give four short answers: **Confidence** (strength of evidence and biggest
  gap), **Acceptance** (met, failed, or unproven criteria), **Worth keeping**
  (one decision supported by evidence, or none), and **User impact** (observed
  benefit, or not observed). End with **Ready**, **Fix first** for a material
  defect, or **Insufficient evidence** for a missing required pass or material
  unresolved claim. The verdict does not authorize edits or release.

For a change that is ready to merge, use `make-pr-easy-to-review` to shape the
commits and the reviewer notes. Do not re-implement the change here.

## Gotchas

- A new dependency is a review finding, not a detail. Check its maintenance
  status, its license, and what it costs the bundle or the build. A package that
  saves ten lines and adds an unmaintained transitive tree is a loss.
