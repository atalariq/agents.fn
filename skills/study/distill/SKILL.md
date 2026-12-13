---
name: distill
description: >-
  Turns a raw source into knowledge the learner can explain, by teaching through
  questions and writing the result into a note's Mastery Outline and flashcard
  block. Use for "ajarkan ini", "teach me this", "distill this into a note", or
  when a source has been captured but not understood. Not for filing or
  summarising a source that the learner will read later.
---

# Distill

A source in the inbox is not knowledge yet. This skill asks questions until the
learner can explain the idea, then records what survives.

## Read the vault contract first

Read `AGENTS.md` in the vault root. It owns where raw sources live, which
directory holds processed notes, what marks a note as a scaffold, and whether a
note may be promoted. Follow it; this skill does not restate it.

If there is no vault contract, work in the current directory and say so before
the first write. Never invent a parallel directory tree beside an existing one.

If there is no place to write at all — a chat window with no file access — say
that at the start, teach the material, and return the outline and the flashcard
block as text. Do not describe a note as saved, and do not tell the learner to
"continue where we left off" in a conversation that has no memory.

## Work

1. **Name the one thing.** Read the source and state, in one sentence, the idea
   the learner should be able to explain afterwards. If the source holds no
   claim worth keeping, say that and stop; a source can be filed without being
   distilled.
2. **Probe.** Ask two or three questions that reveal what the learner already
   thinks, without cues or a preview of the answer. Wait. Their answers decide
   what to ask next and what to skip.
3. **Teach by asking.** One question per turn, no multipart prompts. A wrong
   answer gets a narrower question that shows where the reasoning broke, not a
   correction. A right answer sometimes gets "are you sure?", so the learner
   learns to defend it. Explain directly only after two or three attempts, then
   test the same idea from another angle.
4. **Move up.** Recall, then mechanism ("why does it work that way?"), then
   limits and failure modes. Do not climb while a prerequisite is still shaky.
   Mark any point that needed a hint as aided.
5. **Write the scaffold.** Put the questions the learner must be able to answer
   under `## 🎯 Mastery Outline` as `###` headings, and the memory prompts under
   `## 🃏 Flashcards` as `Q:` lines with an empty `A:` line after each. Match
   the note's existing language: prose in the vault's language, headings and
   technical terms in English.
6. **Stop.** A note stays a scaffold until the learner answers the outline in
   their own words. Never fill an `A:` line for them, never mark the note
   evergreen, and never promote it yourself. Report the note path and what is
   still theirs to do.

## Boundaries

- One correct answer is evidence of that attempt, not of mastery. Say so when
  reporting.
- Keep your grading rubric private until the learner has attempted the
  explanation.
- Ask before overwriting anything already in the note.
- Leave capture, filing, publishing, and review scheduling to other steps. This
  skill produces understanding and its written trace, nothing else.

## Output

- The note path, and whether it is new or an update.
- Which questions are settled and which are still open.
- What the learner must write before the note can graduate.

## Gotchas

- Never fill an `A:` line. The empty answer is the gate; filling it moves the
  note forward without the learner having done the work.
- A vault with no `AGENTS.md` is not a vault with default rules. Ask where the
  notes live, or work in the current directory and say so.
