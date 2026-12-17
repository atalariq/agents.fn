---
name: standup
description: >-
  Builds an accountability-focused standup report from real work evidence.
  Use for “standup”, “daily standup”, “laporan standup”, “what did I do
  yesterday”, or a daily check-in that needs yesterday’s results, today’s
  commitments, and blockers. Reads local git history, GitHub activity, and the
  aven task queue when present. Not for session handoff (use handoff-write) or
  retrospection (use retro).
---

# Standup

Produce a short standup from evidence: yesterday’s movement, today’s
commitments, and real blockers. Accountability is the point, so every claim
comes from a commit, task, or the person’s own statement; nothing is invented.

1. **Fix the window.** Default to the last working day: yesterday, or Friday
   when today is Monday. Use the requested date or range when given. Identify
   the author from `git config user.name` and `git config user.email`, or the
   named person and repo.
2. **Collect yesterday’s evidence.** Search the named repositories, or ask for
   the workspace root; never scan all of `$HOME`. For each repo run
   `git -C <repo> log --since=<start> --until=<end> --author=<you> --format='%h %s'`.
   If `gh` is authenticated and the work lives on GitHub, add authored PRs or
   issues with `gh search prs --author=<you> --updated=<date>` (and the issues
   equivalent). If `aven` is available, list finished tasks with
   `aven list --status done -A` and open work with `aven list --open -A`.
3. **Collect today’s commitments.** Use current state, not guesses: `aven`
   active and ready tasks (`aven list --status active -A`, `--ready`), recent
   handoff notes, and open branches or PRs. Name unfinished items from
   yesterday as carried over. When no task source exists, ask the person whose
   work is being reported for the top one to three commitments; do not derive
   them from yesterday’s commits.
4. **Name blockers.** Read `aven list --blocked -A` and the person’s own
   statement. If there are none, say “none”; do not manufacture blockers.
5. **Write the report.** Output three sections in the requester’s language, short
   enough for chat. Use `to-wa` when it goes to WhatsApp.
   - **Yesterday** — results grouped by project, each tied to a commit, PR, or
     task ref in parentheses. Commit messages are raw evidence; turn them into
     outcomes instead of listing every hash.
   - **Today** — the planned items, each tied to a task or the person’s words.
   - **Blockers** — real blockers and what would unblock each one.
   Keep the report in chat unless the requester asks for a file. End with one line
   naming what must be reported done next time. Where evidence is missing, say
   so instead of filling the gap.

## Gotchas

- Do not invent “today” or blockers from yesterday’s commit titles; ask or
  write “none”. A plausible guess breaks the accountability the report is for.
- A task that stays active across days is a carry-over, not an accomplishment.
  Say that plainly.
- Skip the GitHub and aven steps silently when those tools are absent or
  unauthenticated and state which source was unavailable.
