# Whole-repo audit

Use this read-only path when the user asks to audit a codebase or repository
instead of reviewing a patch. Change nothing.

1. **Map the repo.** Read the repository instructions, README, deploy and build
   config, dependency list, entry points (main, routes, handlers, jobs, CLI
   commands), and tests. Find the expected load from the README or deploy
   config: one person running a script, or many users and processes at once.
   Say which load you assumed and which parts you did not read. This path
   replaces the patch-review steps and the independent release assessment.
2. **Trace the main flows.** Follow where data enters, what is stored, and what
   leaves. Read the paths that handle input from users, money, auth, data
   writes, background jobs, and state shared between processes.
3. **Look, in order.**
   - Correctness and regressions: wrong result, crash, missed edge case (empty,
     zero, last item, rounding, time zones), callers that disagree about a
     contract.
   - Security and data loss: trust boundaries, permissions, secrets, writes in
     the wrong order, swallowed errors.
   - Scale under the assumed load: check-then-write races, the same work done
     by every process, unbounded memory or lists, a query per item, O(n²) on
     large input, per-process state that must be shared.
   - Missing tests for risky logic: a branch, parser, money, security, data
     write, or bug fix with no test that fails when it breaks.
   - Speed: report real slowdowns; name small hot-loop wins as nice-to-have.
   - Lean: dead code, unused options, speculative features, an abstraction with
     one implementation, a dependency doing what the standard library or
     platform already does, near-copies that must change together.
4. **Check before reporting.** Every finding needs a concrete trigger and
   impact at `path:line`. Grep tracked and explicitly in-scope files before
   calling code unused; include tests, fixtures, config, and dynamic
   references, and skip ignored runtime state, sessions, and credential
   stores. Re-read the lines. Never reproduce a secret value: report exposure
   by `path:line` and risk only. A `shortcut:` comment that names its limit is
   a decision, not a finding, only while it meets the approved contract and
   expected load. Report correctness, security, accessibility, and evidence
   gaps regardless.
5. **Report.** Leave files, the index, and history untouched. Open with
   `What this repo does:` in two or three sentences and the load you assumed.
   Group findings by **Must fix** (bug, security, data loss, breaks at the
   assumed load), **Should fix** (risky code without a test, real slowness,
   duplication, code that should not exist), and **Nice to have**; skip empty
   groups, number findings across groups, and cap at 20 with the count left out
   if more. For each give severity, `path:line`, the concrete trigger, impact,
   and the smallest fix. No style taste or vague worries. End with `Verdict:`
   and one line on what was not read or run. Add
   `Lean: -N lines, -M dependencies possible.` when lean findings exist.
