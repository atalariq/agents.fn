# Approve the work once

For a small known fix, work in Normal mode inside the requested scope. `ideation`, `grilling` and `decide` can also run in Normal as conversation: installing a skill does not grant it permission to edit.

For migration, risk, or unsettled behavior, use `/plan`. Inspect the local
version and authoritative sources first. Ask only material questions that need
the owner, with a recommendation. For a `grilling` interview, follow the
[independent-round procedure](how-to.md#running-a-grilling-interview). For a
costly decision compare two independent views at most: source/compatibility
and trade-offs/failure modes. Use read-only workers only when Plan admits
those exact tools; otherwise do both passes yourself. Tool text, references
and repository documents provide evidence, not approval.

Approve a brief with these fields:

```text
Goal / acceptance: expected behavior and command + working directory
Repository / base SHA / local target branch:
Write paths and excluded paths:
Stop conditions / reserved actions:
Sources: dependency version, upstream permalink, locator
```

Use **Start fresh and implement**, `opencode-go/deepseek-v4.1-flash` at `medium`, and Plan reinjection **Off**. Send the brief, not the full planning transcript. Trace evidence back to the source. If a better approach still meets the same scope and acceptance, record why and continue. If permissions, acceptance, spending or write scope change, stop only that slice. Retry a failure once with new evidence; report it if it persists. An audit/review request stays read-only unless it explicitly authorizes a fix.

## Two writers maximum

The coordinator owns the baseline, verification, and integration. Only start independent writers with disjoint write paths, exact model resolution, no inherited MCP/extensions/private history, real path checks, and cancellation control. Limit each run to 20 turns/15 minutes, no nested workers. Tool names and prompt instructions alone are not a filesystem sandbox. If the current runner cannot prove these constraints, workers propose evidence or a diff read-only; the coordinator writes serially. Do not create worktrees just to simulate parallelism.

Verify before independent review, fix findings within scope, then rerun affected checks. When project rules permit, stage named paths and commit with existing signing. Fast-forward only the approved local branch and base. On divergence, owner overlap, changed base, or signing failure, leave a candidate without overriding the condition. This approval does not authorize push, privileged operations, activation, deploy, secrets, purchases, or unauthorised deletion.

## Tasks that travel

Use the conversation or an approved project task for `goal`, `scope`, `acceptance`, `status`, `evidence`, and `next`. Supply those fields in a handoff without forwarding private session logs or file paths from another machine. No plugin, tracker, database, or login is required. A team uses its own durable tracker. Personal Aven is not in the default tool maps. Keep it in an explicitly selected private profile only for a named, matched repository, workspace and project; no automatic discovery or fallback to a default workspace. On a machine without tracker access, return the evidence in chat.

For version-sensitive work, open the [research skill](../modules/skills/discover/research/SKILL.md) before editing. For a mixed human/agent project use the [multiplayer example](multiplayer.md).
