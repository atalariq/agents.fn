---
name: deslop
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
description: >-
  Removes AI-generated code noise introduced in a diff while preserving
  behavior. Use for “deslop this patch,” “remove AI slop from this diff,”
  or a focused cleanup of newly added comments, casts, guards, or nesting.
---

# Deslop

1. **Set the boundary.** Use the requested diff or the branch's merge base
   with its integration target. Include staged and unstaged hunks and
   in-scope new files. Keep unrelated and pre-existing edits intact. If the
   base is unclear, resolve it before editing. Record current results for
   the documented checks that exercise the changed behavior, or record a
   starting result. Leave maintainer-only checks to the maintainer.
2. **Delete before adding.** In changed hunks, remove dead wrappers, redundant
   guards on trusted paths, and `any` casts when the real type suffices.
   Flatten needless nesting and follow nearby style.
   Prefer deletion or reuse over abstraction. Preserve supported inputs,
   outputs, side effects, errors, and validation at trust boundaries.
3. **Apply the no-comments checklist.**
   - [ ] Remove narration, banners, stale scaffolding, and commented-out code.
   - [ ] Make surprising local logic clear with names or structure where a
     small rewrite suffices. Keep one line for a constraint the code cannot
     express; check claimed upstream constraints against their source.
   - [ ] Keep required headers, public contract docs, and necessary tool
     directives. Inspect suppressions before retaining or removing them;
     never replace one with a broader escape.
4. **Rerun the checks.** Review the cleanup diff and rerun the checks that
   proved the original patch, including relevant tests and type checks. If
   a cleanup edit causes failure, undo only that edit and rerun. If a
   material behavior cannot be verified, leave that cleanup out.

Finish when each retained cleanup is inside the agreed diff and its relevant
checks match the starting result. Report the cleaned paths, commands and results,
and any cleanup left out. Report behavior bugs separately.

## Gotchas

- Run `git blame` before simplifying something that looks odd. Code that
  survives a rewrite usually survived a bug; the fix is a comment naming the
  constraint, not a deletion that brings the bug back.
