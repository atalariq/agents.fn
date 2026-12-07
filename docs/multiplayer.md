# One change with teammates and agents

Start with one common journey and measure where it waits. [DORA](https://dora.dev/capabilities/platform-engineering/) recommends a minimum viable platform with clear feedback, and [small batches](https://dora.dev/capabilities/working-in-small-batches/) make work independently testable. Do not use plugin counts or task throughput as a proxy for delivery.

| Record | Source of truth |
| --- | --- |
| Design, decisions, comments and diagrams | CollabMD vault backed by a dedicated docs folder/repo |
| Task status, dependency and owner | The project's tracker; no personal board or session IDs |
| Code, test receipts and release | Git, PR and CI; link to a specific RFC revision |

## Example: fallback for a missing status label

1. In `RFC-001`, agree that the CLI prints `unknown` for an omitted status and still exits successfully. An ADR records the rejected option of adding a required field. The task names the base SHA, acceptance and coordinator.
2. Assign implementation and its unit test (`src/status.*`, `tests/status.*`) to one writer; assign the example and usage text (`docs/usage.md`) to another. Both start at the same approved base. Shared files, such as a schema or lockfile, have one writer or an ordered handoff.
3. Each writer sends a diff, test outcome and remaining checks. An independent reviewer inspects both against the acceptance; CI runs the integrated tests. A human reviews before merging, using required review and status checks if the project supports [GitHub branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).
4. If the increment fails after merging, revert the named merge/change through the normal PR and CI path, link the receipt to the original issue, and keep the decision history. If only one slice fails verification before merge, fix that slice or leave it out; do not broaden the other writer's scope.

## CollabMD access and recovery

Use a protected workspace and named, expiring Agent Connections. Give scouts read access and restrict edit access to the dedicated docs workspace as needed. Confirm scope with a harmless negative test. Revoke the connection when the work ends or access changes; do not send tokens in a handoff. [CollabMD's remote agent tools](https://github.com/andes90/collabmd/blob/master/docs/ai-agents.md) use revision checks and do not commit or publish. On revision conflict, read the fresh document and redo the bounded edit; do not overwrite another participant's change. Treat WebMCP in a signed-in browser as a different authority path.

For Git-backed startup, use a read-only deploy key unless a separate writer is necessary. A dirty checkout does not fast-forward on restart; inspect local changes and compare revisions before retrying. See [CollabMD Git deployment](https://github.com/andes90/collabmd/blob/master/docs/private-git-deployment.md). Deploy, access changes, and real team setup are outside this example.

Compare request-to-first-green-PR time, waiting time before human review, and rework rounds to a previous comparable change. The example defines what to record; it is not runtime evidence for CollabMD or a claim of productivity gain.
