---
name: pitch-jury
description: Prepares a jury or accelerator pitch from the event rubric outward, with a timed script, a demo of one flow, labelled claim evidence and the judge questions to expect. Explicit owner invocation only.
disable-model-invocation: true
license: MIT
---

# Pitch to a jury or accelerator

Run only when the owner explicitly invokes this skill. The event's rubric and
time limit outrank any template, including this one. Ask for the rubric, the
time slot, the audience and the format before writing a single line; if any is
missing, write the practice version and label it as practice.

## Steps

1. **Start from the rules.** Record the event, panel or accelerator, the time
   limit, whether slides or a live demo are allowed, the judging criteria and
   their weights, and the audience's prior knowledge. If the event is unknown,
   use the three-minute practice rubric below and mark the artifact
   `PRACTICE — rubric is a stand-in`.
2. **Map rubric to message to evidence.** Build a table with one row per
   criterion: what the judges score, the one message that answers it, and the
   artifact that proves it (a result, a recording, a participant count, a
   commit, a contract). A row without evidence is the next thing to fix, not a
   line to pad.
3. **Write the claim list.** Mark every factual claim as **measured** (with the
   number and where it came from), **indication** (small sample, directional),
   or **hypothesis** (not tested). The pitch may say a hypothesis, but the word
   "hypothesis" must be audible or visible. Never call an indication a result.
4. **Choose one flow for the demo.** The flow a judge remembers, not the
   feature tour. Prepare a backup screenshot or recording for every step and a
   second machine or a plan for a failed network. Rehearse the click path until
   it fits the slot with the narration.
5. **Write the script with timestamps.** Practice rubric for three minutes:
   problem 25s, solution and demo 70s, evidence 35s, feasibility and team 25s,
   ask 15s, buffer 10s. For another slot, scale the same order; keep the ask
   last and short. Plain sentences, active voice, no jargon the judges do not
   share.
6. **Prepare the questions.** Five questions the judges are most likely to
   ask, each with a short answer and the evidence behind it. Include the two
   the team wants to avoid; an unanswered question is a finding about the
   business, not about the slide.
7. **One ask.** State exactly what is wanted (a meeting, an introduction, a
   pilot, an investment amount and use), and what the next step after the pitch
   is. "What do you think?" is not an ask.

## Output

Markdown files in the project, not a slide generator: `pitch/rubric-map.md`,
`pitch/claims.md`, `pitch/script-<minutes>m.md`, `pitch/qa.md`. Each script
stage carries its timestamp, the message and the evidence it points to. Add the
demo steps and their fallback line by line.

Done when the script fits the time limit when read aloud at a normal pace, every
claim in it appears in the claim list with a status, and one person who did not
hear the conversation can follow the rubric map alone.

## Don't

- Don't invent traction, market size or a pilot result; label the gap.
- Don't present a design mock or a synthetic walkthrough as user evidence.
- Don't let slides, animation or a demo replace the ask.
- Don't reuse an investor pitch for a student jury, or the reverse, without
  checking the rubric again.

Grounding for clarity, not a script to copy: [How to Pitch Your Company
(YC)](https://www.ycombinator.com/library/4b-how-to-pitch-your-company) and
[Practical Design: Pitching
(YC)](https://www.ycombinator.com/blog/practical-design-pitching/). Event
rubrics usually ask a subset of: what it does, the insight, progress, business
model, team and the ask.
