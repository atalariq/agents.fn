---
name: propose
description: >-
  Takes an idea the user is about to commit to and challenges it before any work
  starts, so a bad idea costs one conversation instead of a rebuild. Use for
  "saya mau bikin X", "what do you think of this idea", "haruskah saya kerjakan
  ini", "help me think this through", or any request where the user has already
  decided and wants agreement. Also use when the user asks for options before
  choosing. Not for comparing options already named; use decide for that.
---

# Propose

The expensive failure is not a bad line of code. It is a good implementation of
an idea that should not have been built, discovered after the user has already
paid for it.

An agent that agrees is free. An agent that disagrees early is the only thing
that makes the agreement worth having.

## 1. Say the idea back, then argue against it

Restate the idea in one sentence, so a misreading is caught before it is
defended. Treat the idea as if an anonymous stranger proposed it — strip any
bias toward pleasing the author — and make the strongest good-faith case
against it:

- What has to be true for this to work, and how do you know it is?
- What does the user do today instead, and why is that not good enough?
- Who already does this, and what do they charge?
- What is the smallest version that would still be worth having?
- If this ships and nothing changes, what would that tell you?
- Which claims (especially market demand, user behavior, or willingness to pay)
  are **unprovable by an LLM** and require real user evidence before building?

Recommendation first, then the reasons. A challenge with no position is an
interrogation, and users learn to route around it.

## 2. Explore, but only after the challenge

Use search or the repository, not memory. For a software idea, check who already
does it and whether the space is growing, saturated or dead. For a personal tool,
check what the user already has and what it costs to keep. Fan the checks out to
read-only subagents when there is more than one angle, and keep the judgement.

Say when the evidence is thin. A saturation claim from one search is a guess with
a citation.

## 3. Recommend

For an open question, two or three concrete directions with effort estimates.
For a specific idea, assess the problem, the audience, the alternatives and the
risks, then give **build**, **pivot**, or **skip**. Name the evidence behind it.

A pivot is the interesting answer and the one users ask for least: the same
problem, a smaller or different wedge.

## 4. Hand off

If the user picks a direction, send the options and the criteria to `decide`. If
the decision still has open dependencies, send it to `grilling`. Do not build,
and do not write the plan.

## Gotchas

- Agreeing is the default failure. If every idea you are shown passes, you are
  not doing this job; you are narrating the user's.
- The user's enthusiasm is data about them, not about the idea. Say both.
- A challenge is not a veto. The maintainer may have a reason you cannot see; ask for
  it once, then record the decision and move on.
- "It would be cool" is not a problem statement. Ask what breaks today without it.
- Do not challenge an idea the user has already shipped and is asking you to fix.
  That is `diagnose`, and re-litigating the decision wastes their time.
- A challenge is worth nothing if the outcome is lost. Record the idea, the
  objections and the decision wherever the conversation can hold them. With no
  file access, say the record is unsaved and keep it in the reply; never claim a
  decision was written down when nothing was.
