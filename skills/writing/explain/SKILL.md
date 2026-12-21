---
name: explain
description: >-
  Turns a long document, a concept, a piece of code, or an error into what one
  reader needs. A document becomes a decision-ready digest; an idea or an error
  becomes an explanation at the level that reader can follow, ending with where
  their grasp is still thin. Use for "summarize this document", "ringkas
  dokumen ini", "give me the key points", "do I need to read this", "explain
  like I am", "ELI5", "dumb it down", "jelaskan sederhana", or "explain this to
  my boss". Not for polishing prose that already exists (use prose-edit), and
  not for turning text into a chat message (use to-wa).
---

# Explain

Two requests share one job: make something a specific reader can use. A document
becomes a decision-ready digest; an idea, a piece of code, or an error becomes an
explanation at the reader's level. Both start by naming the reader and both end
by naming what is still open.

## Pick the shape

| The request | Shape | You return |
| --- | --- | --- |
| a file, report, contract, paper, or thread to "summarize", "ringkas", "do I need to read this" | Digest | the five blocks below |
| a concept, code, error, or process to "explain", "ELI5", "jelaskan" | Explanation | the explanation and the thin spot |

When a request asks for both, digest first, then explain the part the reader will
act on.

## Name the reader first

- **Digest:** ask for the role, why they are reading, and what they will do with
  it. A digest without them is generic, so ask before reading.
- **Explanation:** decide what the reader already knows and what they will do
  with the answer. A request that names a person ("my boss", "a junior dev")
  already fixes the level. When nothing is named, ask once; if the reader cannot
  be named, pick the level and say you picked it.

| Reader | What they can take |
| --- | --- |
| new to the field, or a child | one idea per sentence, no jargon, a concrete analogy from their world |
| student or junior developer | the proper term once, defined in a clause, then used normally |
| engineer from another domain | the mechanism and the trade-offs, no basics |
| manager or director | outcome, cost, risk, and the decision waiting for them |
| family or friend | no jargon at all, their own daily-life reference, a warm tone |

Never talk down. A child-level explanation should be delightful, and a manager's
should respect their intelligence while bridging the gap.

## Digest: the five blocks

Produce them in this order.

1. **Executive summary** — 3 to 5 sentences: what the document is, its central
   claim, and why it matters to this reader.
2. **Key points** — 5 to 10 bullets, each naming the section, heading, or page it
   came from.
3. **Implications for your role** — 2 to 4 bullets that tie the findings to the
   reader's stated purpose. Label an inference as an implication, not a finding.
4. **Numbers that matter** — the figures, dates, and thresholds a decision would
   turn on.
5. **What the document does not cover** — gaps the reader might assume are
   addressed.

Read the whole document first. On a long one, read the structure first, then pass
through the sections that bear on the reader's purpose. Keep quotation short; a
digest that is 40 percent quotes is not a digest.

## Explanation: four steps

1. **Read the source before explaining.** The file, the function, the whole error
   text. For an error, find the root cause before explaining the symptom.
2. **Say what it is in one sentence**, in the reader's own vocabulary.
3. **Use one analogy** from something they already know, then add only the detail
   their level needs. Technical readers want the mechanism, the edge cases, and
   the design trade-off; non-technical readers want the idea and what it means
   for them.
4. **Close with the "so what"** and name the thin spot: what this reader still
   cannot do, or would still get wrong.

For code, give the purpose before the mechanism. Nobody needs the syntax until
they know why the code exists.

## Constraints

- Never summarize or explain a source you could not fully read. Say what was
  unreadable instead of reconstructing it from the filename or a fragment.
- Never invent a number, name, quote, result, or citation. An inference stays
  labelled as one.
- Quote sparingly, and only where the exact wording carries the meaning.
- For a very non-technical reader, the core idea at 80 percent accuracy beats an
  accurate explanation that loses them. Say what you simplified when the
  simplification costs precision.

## Gotchas

- A digest without the reader's role is generic and half as useful.
- A file the tool cannot read is not a file you can explain.
- Adding "further reading" hands back the work you were asked to do.
- State the level you assumed when the request named nobody, so the reader can
  correct it in one line instead of discovering it mid-way.
- Do not guess at what an error means from its first line. The stack trace is
  evidence; read it.

## Output

Return the digest or the explanation and nothing else: no preamble, no promise of
what you are about to do, and no offer to go deeper.
