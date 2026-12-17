---
name: orchestrate
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
description: >-
  Splits agreed work into lanes, assigns each to a person or an agent, and runs
  them without two writers touching one file. Use for "orkestrasi tim", "bagi
  kerjaan ini", "run these in parallel", "who does what", or once a spec has
  tickets and the work has to actually move. Not for slicing the work; use
  to-spec for that.
---

# Orchestrate

Takes tickets that already exist and runs them. Slicing is `to-spec`; this is
assignment, isolation, handoff and merge.

## 1. Lanes

A lane is a unit of work with one writer and a disjoint write scope. Derive the
lanes from the tickets' write paths, not from who is available: two tickets that
touch one file are one lane, or an ordered handoff.

State each lane's paths. If two lanes share a path, merge them or order them
before anyone starts.

## 2. Assignment

| Lane kind | Give it to | Needs |
| --- | --- | --- |
| Mechanical, well-bounded, checkable | An agent | The proof command and, for code, a worktree of its own |
| Ambiguous, needs a judgement call | A person | The decision it must make, and the deadline |
| Review, audit, adversarial read | A different model family than the author | The artifact only, never the transcript |

Never assign a lane to an agent when the acceptance cannot be checked. An agent
without a proof produces a plausible diff and a confident sentence, and the
reviewer pays for both.

## 3. Isolation

- One writer per worktree or directory. Two agents in one checkout will overwrite
  each other and neither will notice.
- Each lane starts from the same approved base revision. Record it.
- A shared file has one writer or an ordered handoff. There is no third option
  that ends well.

### How the isolation actually happens

- An agent lane gets its own git worktree on its own branch, cut from the
  recorded base. A subagent runner that offers per-child worktrees should be told
  to use one; a lane sharing the caller's checkout is not isolated.
- A worktree isolates files, not commits. The lane commits on its branch and
  returns the branch name. It does not merge, and it does not push.
- A read-only role needs no worktree, because it writes nothing. Sending a
  read-only child to a worktree buys isolation from a risk that does not exist.
- The coordinator merges, one lane at a time, in dependency order, and only from a
  clean tree. Two merges at once collide on the index even when the files are
  disjoint; that failure is silent until the index lock appears.
- Keep the ledger outside the lanes: one row per lane, updated as each lands. A
  ledger inside a worktree dies with the worktree.

### When the work is not in a repo

A lane is not only a code branch. A report section, a demo, or one bounded
experiment follows the same rules: one owner per artifact, a named reviewer, and
a proof someone else can inspect. Use the project's own files, tracker, and
review process instead of a git worktree; a human review the project requires
stays required, and an agent review only adds to it.

## 4. Handoff format

Every lane returns the same four things, whatever it is:

- the branch or commit, and the base it started from;
- the proof command and its output, pasted, not summarised;
- what it did not do, and why;
- the one next action, or "ready to merge".

A lane that returns a diff without its proof has not finished.

## 5. Failure

A lane that fails stops that lane, not the merge. Report it, keep the other
lanes, and reassign or shrink the failed one. Never fix a failed lane by widening
another lane's scope; that is how one broken change becomes two.

If a lane misses its deadline with no report, treat it as failed. Silence is not
progress, and a quiet lane blocks the merge while looking busy.

Evidence carries the other way too. A lane that did not touch a check keeps its
earlier passing result for that check; rerunning everything after every lane is
how a merge takes an afternoon. An unavailable check is a coverage gap, never a
pass and never "not applicable": name it in the report.

## 6. Merge

Merge in dependency order, then run the integration proof on the merged result:
the checks that only make sense once every lane has landed.

Review comes after the merge candidate exists and before it ships. The reviewer
must not be the author of the lane it reviews, and on a small team that means a
different model family rather than a different person.

## Gotchas

- Parallel lanes are only parallel when their write scopes are disjoint. Owners
  being different does not make paths different.
- An agent lane needs a worktree. Sharing one checkout is the most common way
  this goes wrong, and it goes wrong silently.
- A human lane with no deadline and no next-action field is a lane that will
  finish after the release.
- Do not merge before the integration proof, even when every lane passed alone.
  Each lane proved its own scope; nobody proved they compose.

## Output

- The lane table: paths, owner, base revision, proof.
- What landed, what failed, and what is still open.
- The integration proof result, and who reviewed.

## Where this stops

This skill ends at a reviewed integration candidate: every lane landed, the
integration proof ran on the merged result, and someone other than the author
reviewed it. It does not push, tag, announce, or run the release checklist.
Hand the candidate to `ship`, which owns delivery and the maintainer-only stops.

Re-review at that boundary only if the work moved after this skill finished. A
candidate that has not changed does not need its proof run twice.

## Gotchas

- Keep a ledger: lane, owner, base revision, state, and the last proof result.
  When the session dies mid-run, the ledger is the only thing that tells the
  next one which lanes landed and which need redoing.
