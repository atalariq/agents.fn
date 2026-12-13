# Why this is shaped the way it is

## The problem

An agent that can edit files, run commands, and call other models is not short
of capability. It is short of three things: a boundary it cannot cross by
accident, a stopping rule, and a way for the next session to know what happened.
Everything here exists for one of those.

## A small shared floor, adapters on top

`GLOBAL.md` holds scope, decisions, evidence, approval, and communication. It
names no path, no slash command, and no tool, because it is also pasted into a
harness that has none of them. Anything that only one harness can do belongs in
that harness's adapter, which adds its own mechanism and says which conditions
it can enforce.

A chat window with no tools cannot apply a policy. It can only say which claims
it did not verify. That is why the floor asks for the distinction rather than
claiming enforcement everywhere.

## One plan, one builder

The expensive failure is not a bad line of code. It is a builder that starts
from a different understanding of the goal than the planner had. A transcript
does not fix that: the builder reads it differently, skips the parts that look
obvious, and fills the gaps with its own defaults.

The plan fixes it by carrying the parts that are easy to lose: the decisions
already made, the alternatives that were rejected, one example of a correct
result, one example of a result that looks plausible but is wrong, and the proof
that tells them apart. The builder reads the plan and the repository, not the
planning conversation. The reviewer reads the same plan.

`to-spec` is for a team or a change with several writers: it writes the
decision record and slices it into tickets. It adds coordination, not proof.
For one builder it is paperwork, so the
default is `writing-plans`.

## Effort before model

A cheaper model at a higher effort usually beats a model switch for a bounded
change. DeepSeek V4.1 Flash exposes `low`, `high`, and `max`; `medium` and
`xhigh` map to `high`. Start at `high`. If the proof still fails after a review,
raise to `max`. Switch to a frontier model when the work is a heavy plan, an
independent audit, or a change where a wrong start is expensive.

## Checks that can fail

A check that cannot fail is not proof. Every acceptance criterion names a
command or procedure, the working directory, and the result that distinguishes
the correct behavior from a plausible wrong one. A unit test that never calls
the changed path is not proof of the user-facing behavior. A config evaluation
is not a build, and a build is not a running system. The plan says which one it
means.

## Gates, not ritual

Every stop has a reason that survives the model that wrote it:

- **Scope** stops a helpful neighbor change from landing in someone else's
  diff.
- **Evidence** stops "I intended to run the tests" from reading like "the tests
  pass". A config evaluation, a build, and a runtime check are different
  evidence, and the stop asks which one you have.
- **Approval** is where the owner keeps the keys: push, activate, deploy, secret
  edits, money. An agent that crosses that line silently has not been more
  helpful.
- **Handoff** is the only thing that survives the session. A handoff that names
  the artifact, the evidence, and the one next action is what lets a different
  model pick up tomorrow.

`ship` composes those stops instead of replacing them. It runs only when
invoked, it only runs model-invokable skills, and it stops at the four points in
[how-to.md](how-to.md). When it names a manual-only skill, the owner decides.

## Why no Plan mode in Pi

Pi's Plan extension added a second workflow, a second tool policy, and a second
set of rules to keep in sync. The same decisions can be settled with `grilling`
in Normal mode, and the plan carries the result. OpenCode keeps its own Plan
agent for the cases where the harness should enforce a read-only boundary; the
workflow does not depend on it.

## Why documents and not a wiki

The repository is the single source. A GitHub Wiki would need a second sync step
and would drift the first time a skill was renamed. Four pages (a tutorial, a
how-to, a reference, and an explanation) cover learning, choosing, looking up,
and understanding, which is all the material this repository has.

The same reasoning applies to the skill library: one directory per skill, one
slug per directory, and categories that describe the reading order rather than a
second physical layout.
