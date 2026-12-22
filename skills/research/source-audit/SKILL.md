---
name: source-audit
description: >-
  Critically audits an article, study, post, or other source for reliability
  before the user acts on it. Use when the user pastes or links content and asks
  "check this", "is this reliable?", "fact-check", "evaluate this research", or
  "what do you think of this article". Use research when the task is to answer
  a question from several sources and write a cited note.
compatibility: Needs the source text or web access to check claims and citations. A chat without tools can still audit pasted text but cannot verify external references.
---

# Source audit

Audit the source, then give one direct verdict the user can act on. Do not
equate a confident tone, a peer-reviewed label, or a polished layout with
reliability.

## Audit

1. **Fix the object.** Name the source, its author or publisher, its date, and
   the claim the user cares about. If the user asks about one claim, audit that
   claim first and use the rest of the source as context.
2. **Check claims against evidence.** List the load-bearing claims and what
   supports each one. Flag missing citations, misread sources, correlation
   presented as causation, and numbers without a method or denominator.
3. **Check the source.** Identify who wrote and published it, their incentives
   and track record, whether it is primary research, reporting, or opinion, and
   whether the date matters for the topic.
4. **Look for bias and gaps.** Check funding, selection, framing, and
   publication incentives. Name missing counterarguments, weak sample sizes or
   scope, and any retraction, correction, or dispute.
5. **Cross-check.** Find independent sources that support or contradict the
   load-bearing claims when the tools allow it. If you cannot check something,
   say so; do not fill the gap with a guess.

## Output

Use this structure exactly:

### Verdict

One sentence: `Reliable`, `Use with caution`, or `Unreliable`, and the single
biggest reason.

### Key issues

At most six specific problems. Quote the exact claim or phrase when it helps.

### What to verify independently

Three concrete checks the user should make before relying on the source, with
where to look for each.

### What this source is actually good for

Name the use it can still support, even when it is flawed.

## Gotchas

- A peer-reviewed paper can still have a weak sample, a conflicted funder, or a
  claim its own data does not support; check the method and funding before
  passing it.
- "Opinionated" is not the same as "misleading". Judge whether the evidence
  supports the claim, not whether the conclusion is comfortable.
- A source that is solid does not need invented caveats; say it is reliable and
  name the limits you actually found.
