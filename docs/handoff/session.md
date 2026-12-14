## Goal

In `agents.fn`, reduce the effort of choosing skills and keeping track of a branching request. Have the agent state its interpretation first, then use the existing skills to move toward a decision, an implementation brief, or a handoff without silently changing the goal or expanding permission.

## Decisions taken (with rejected alternatives)

- Start with the inferred goal, current focus, and any material assumption. Distinguish hard constraints from example solutions. Proceed on low-risk, reversible analysis; ask when an interpretation would change the goal, outcome, write scope, or authority. Park substantial side topics without losing the current question. Reject both mandatory confirmation of every interpretation and silently switching focus.
- Keep one `grilling` skill. Default to a short pass with at most one decision-changing question; deepen only for costly or interdependent decisions. Skip the interview when the request is already clear and easy to reverse. Reject a separate fast skill and exhaustive questioning by default.
- During planning or design, the agent assesses the cost of being wrong: what must be changed or migrated, who would depend on the choice, and how hard recovery would be. When an expensive decision is open, present a materially different option, a recommendation, the supporting facts and assumptions, expected results, and what would overturn the choice. A tool, method, reuse, smaller scope, or doing nothing can be a real option. Reject token alternatives for routine work.
- A helper skill answers a bounded question and returns to the calling workflow. `propose` challenges the idea, `decide` compares named alternatives, `pre-mortem` surfaces failure modes, and `architect` develops or records an architecture decision. Resume the unresolved parent question; a recommendation is not owner approval. Reject a merged decision skill and automatic transitions that create new permission.
- Move from confirmed decisions to `writing-plans` only if a plan is requested. Use `deslop` only for in-scope cleanup the diff needs. Verify before reviewing; return from review to verification only for a specific evidence gap or after an authorized fix. Keep `ship` as the existing router. At closure, state the result, remaining gap, and one next action or none. Handoff, tracker updates, and publication are distinct outcomes.
- Mixed Indonesian and English is acceptable in prompts. State the output language when it matters. Defer skill removal, renaming, catalog expansion, and model benchmarking.

## Write scope

Repository: `agents.fn`. Local branch at handoff: `main`, based on `d836ea45b0e64ba9cc00e9e50efc35e3bf90ae78`. The worktree already contains approved work from the earlier skill-adoption and `ship` changes; preserve it. This handoff records approved behavior, not implementation permission. Exact implementation paths have not been approved. Start by reading `skills/plan/grilling/SKILL.md` and tracing how the existing caller receives a helper's result. Propose the smallest named write scope before editing. Do not change harness config, remove skills, update a tracker, or publish under this handoff.

## Done looks like

- A long, low-risk request gets a short interpretation up front, a useful answer on the main point, and parked side topics; it does not trigger a full interview or require choosing a skill name.
- A consequential choice gets a genuinely different option that names its upside, cost, and what would make it lose. A helper's recommendation returns to the open decision instead of ending the session, opening unrelated work, or authorizing a build.
- A clear, authorized, reversible fix proceeds without an architecture ritual. When work stops, the user can tell whether the result was delivered, handed off, or blocked, and what happens next.

## Proof

After implementation scope is approved and the change is made, run `python3 scripts/check-skills.py`, `./scripts/check-public.sh`, `just test`, and `git diff --check` from the repository root; each must exit zero. In Pi with the checkout skill explicitly loaded, try a branching brief with one low-risk decision and a consequential architecture choice that calls a helper. Observe whether the agent states its interpretation, chooses the right depth, resumes the parent question, and avoids unauthorized writes. Record the tested candidate and observed result. These checks have not run for the proposed change.

## Next action

Use `writing-plans` to turn these agreed decisions into a short implementation brief with exact write paths, acceptance checks, and stop conditions. Confirm that scope with the owner before modifying skills.
