---
name: research
description: >-
  Researches a question from primary sources and writes a short, cited note.
  Use for “research this,” “find upstream evidence,” or when a report or
  decision needs several sources synthesized. Use source-audit for a verdict
  on a particular source.
---

# Research

1. **Bound the question.** State what the note needs to answer and which
   version, platform, date range, or language matters. For repository behavior,
   start with the installed or locked version and the relevant source or tests.
   Report **repository version** and **latest stable** separately. Do not update
   a dependency to match a snippet.
2. **Collect evidence.** Read primary sources first: upstream source,
   versioned docs, standards, release notes, or original studies and data. Use
   secondary sources to find leads or fill a named gap. For each consequential
   claim, capture the URL (a permalink when available), publication or revision
   date, and a short passage or precise locator. Use Context7 to find a relevant
   public library/version section, then check the official docs or upstream
   tag/source for claims that change the implementation. Do not send private
   paths, source, task text, or credentials as search queries. If offline, use
   locally pinned source or mark the claim unknown. Mark undated sources and
   record when you accessed them. A search snippet is a lead, not a citation.

   **Fan out when the question spans sources.** Send one read-only subagent per
   source, angle, or version, each returning a claim with its link, date, and
   quotable passage. They collect; you still weigh, and you still write the note.
   Parallel collection is faster, not wiser: two subagents reading the same
   vendor page agree with each other, not with reality.
3. **Weigh sources.** Check who can speak to the claim, how they know, and
   whether their evidence fits the target version or context. Look for
   independent corroboration when a claim is disputed or would change the
   decision. Explain material conflicts and name unavailable evidence.
4. **Write the note.** Lead with the answer. Separate **Findings** (observed
   facts with citations), **Inference** (what follows and under which
   assumptions), and **Open questions** (what evidence would resolve them).
   Put citations beside the claims they support. Save Markdown at the
   requested or documented research path; otherwise return the note in chat.

Before handing off, reread each material finding against its cited passage.
Narrow unsupported claims or move them to **Open questions**, with the
evidence needed to resolve them.
