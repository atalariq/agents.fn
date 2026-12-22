---
name: prose-edit
description: Rewrites or reviews prose that already exists, in English, Indonesian, or mixed Indonesian-English, so it reads like a person wrote it. Use for chat replies, docs, reports, READMEs, commit messages, and any draft that sounds like AI slop. Trigger on "make this sound human", "remove AI slop", "rapikan tulisannya", "ini kok kaku", "cek tulisan ini", and when asked to audit a text for AI tells rather than to draft one. Also trigger when text leans on stock AI phrases, forced triads, or empty closers. Not for writing a new Indonesian text from nothing; use prose-id for that.
---

# Prose edit

Edit text, not code. Keep every fact, number, name, date, quote, citation,
command, path, and code identifier. Match the writer's language and register.

1. **Read the whole text once.** Mark the tells in `references/english.md`,
   `references/indonesian.md`, or `references/mixed.md` for the language in
   front of you. Check paragraph shape too: repeated closers, triads, and the
   same transition after every section are tells at a larger scale.
2. **Ask only when the text cannot be fixed without a fact.** If a claim needs
   a detail you do not have, ask for it or write the plain version without it.
   Never invent a number, name, quote, result, or citation.
3. **Rewrite around the point.** State the claim directly. Cut the run-up, the
   fake objection, and the closer that repeats the paragraph. Keep a contrast
   when the reader actually believes the negative half. Vary sentence length.
   Keep slang, asides, and mixed feelings that carry the writer's voice.
4. **Check the facts.** Compare the rewrite against the source line by line. A
   lost or changed fact is an error. Read the result aloud, then run the
   checklist in the reference you used.
5. **Return the final text.** In file mode, read the whole file first, write
   only the final text, and leave code blocks, YAML, commands, and link targets
   unchanged. Report which sections you covered.

For Indonesian drafting from scratch, or for marketing and website copy that needs
category rules, use `prose-id`. This skill covers the editing layer: the language it
is handed, and the Indonesian and mixed cases that the English copy rules miss.

## Gotchas

- A fluent rewrite that loses a number, name, date, quote, citation, path, or
  identifier is an error, not a style improvement.
- Do not invent a missing fact to keep a sentence smooth; ask or write the
  plain version without it.
- Leave code blocks, YAML, commands, and link targets unchanged; this skill
  edits prose, not code.
