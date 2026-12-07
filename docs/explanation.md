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

## One frontier stage

Paying for a frontier model on every keystroke is a choice, not a default. The
router keeps one expensive model for the stage where mistakes cost the most and
writes have not started: read-only planning, audit and debugging of a heavy
problem. Implementation, scouting and auxiliary requests stay on a cheap model.

The temptation the design refuses is keyword routing. "Review" is a common word
in ordinary work, so the rule needs a risk context as well. File contents and
tool output are attacker-controlled text, so they never set the tier. When the
frontier model is missing, the visible answer is a downgrade, not a quiet switch
to a different expensive model.

A router cannot enforce what the harness does not expose. Subagent model
resolution is one such place: a built-in agent with no pinned model inherits the
parent. The written rule says not to rely on that, the roles we depend on are
pinned, and the limit is recorded here instead of being papered over with a
wrapper that claims enforcement.

## Why documents and not a wiki

The repository is the single source. A GitHub Wiki would need a second sync step
and would drift the first time a skill was renamed. Four pages — a tutorial, a
how-to, a reference and an explanation — cover learning, choosing, looking up,
and understanding, which is all the material this repository has.

The same reasoning applies to the skill library: one directory per skill, one
slug per directory, and categories that describe the reading order rather than a
second physical layout.
