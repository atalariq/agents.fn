# Why this is shaped the way it is

## The problem

An agent that can edit files, run commands and call other models is not short
of capability. It is short of three things: a boundary it cannot cross by
accident, a stopping rule, and a way for the next session to know what happened.
Everything here exists for one of those.

## A small shared floor, adapters on top

`GLOBAL.md` holds scope, decisions, evidence, approval and communication. It
names no path, no slash command and no tool, because it is also pasted into a
harness that has none of them. Anything that only one harness can do belongs in
that harness's adapter, which adds its own mechanism and says which conditions
it can enforce.

A chat window with no tools cannot apply a policy. It can only say which claims
it did not verify. That is why the floor asks for the distinction rather than
claiming enforcement everywhere.

## Gates, not ritual

Every stop has a reason that survives the model that wrote it:

- **Scope** stops a helpful neighbour change from landing in someone else's
  diff.
- **Evidence** stops "I intended to run the tests" from reading like "the tests
  pass". A config evaluation, a build and a runtime check are different
  evidence, and the gate asks which one you have.
- **Approval** is where the owner keeps the keys: push, activate, deploy, secret
  edits, money. An agent that crosses that line silently has not been more
  helpful.
- **Handoff** is the only thing that survives the session. A handoff that names
  the artifact, the evidence and the one next action is what lets a different
  model pick up tomorrow.

`ship` composes those gates instead of replacing them. It runs only when
invoked, it only runs model-invokable skills, and it stops at the four points in
[how-to.md](how-to.md). When it names a manual-only skill, the owner decides.

## Frontier is an explicit choice

A quote, tool result, or the word “audit” does not grant model spend. The current
Pi hook cannot attest both explicit intent and read-only admission, so Auto
dispatches only the cheap model. Select the exact frontier model when a heavy
plan or review needs it. Exact effort and model selection matter more than a
larger default effort.

Plan Mode sees the original Bash command; RTK does not rewrite it there.
Narumiruna still decides which commands and nested tools may run. The Plan
policy and the subagent allowlists reduce accidents; they are not sandboxes.
When the runner cannot guarantee scope or model identity, don't delegate writes.

## Why documents and not a wiki

The repository is the single source. A GitHub Wiki would need a second sync step
and would drift the first time a skill was renamed. Four pages — a tutorial, a
how-to, a reference and an explanation — cover learning, choosing, looking up,
and understanding, which is all the material this repository has.

The same reasoning applies to the skill library: one directory per skill, one
slug per directory, and categories that describe the reading order rather than a
second physical layout.
