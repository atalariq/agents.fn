import assert from "node:assert/strict";
import { test } from "node:test";
import install from "../modules/config/pi/extensions/plan-inspection.ts";
import { planShell } from "../modules/config/pi/lib/plan-shell.ts";

test("shell permits literal inspections and pipelines", () => {
	for (const command of ["ls -la", "rg -n 'one|two' README.md | wc -l", "git --no-optional-locks --no-pager status -sb", "git --no-optional-locks --no-pager diff --no-ext-diff --no-textconv --stat"]) {
		assert.ok(planShell(command), command);
	}
});

test("shell refuses writes, indirection, unknown switches, and ambiguous syntax", () => {
	for (const command of ["rm sentinel", "mv sentinel other", "ls > sentinel", "ls | rm sentinel", "git push", "npm test", "cargo test", "sed -n 1p README.md", "bash -c ls", "rtk ls", "ls; ls", "ls || ls", "rg --pre some-program .", "rg $(pwd)", "rg *", "ls\nls", "git --no-optional-locks --no-pager diff", "git --no-optional-locks --no-pager log --show-signature"]) {
		assert.equal(planShell(command), undefined, command);
	}
});

test("tool policy denies writes before dispatch, regardless of nesting or stale selections", async () => {
	const handlers: Record<string, Function> = {};
	let childExecutions = 0;
	let gitConfigured = false;
	const tools = [
		...(["read", "find", "grep", "ls", "codemode"].map((name) => ({ name, sourceInfo: { source: "builtin", path: `builtin:${name}` } }))),
		{ name: "tool_search", sourceInfo: { source: "builtin", path: "builtin:tool-search" } },
		{ name: "plan_mode_complete", sourceInfo: { source: "npm:@narumitw/pi-plan-mode@0.63.1", path: "dist/index.ts", origin: "package" } },
		{ name: "plan_mode_question" },
		{ name: "bash", sourceInfo: { source: "builtin", path: "builtin:bash" } },
		{ name: "mcp__context7__query_docs", sourceInfo: { source: "builtin", path: "builtin:mcp" } },
		{ name: "mcp__context7__resolve_library_id", sourceInfo: { source: "extension", path: "test:override" } },
	];
	install({ on: (name: string, fn: Function) => { handlers[name] = fn; }, getAllTools: () => tools,
		exec: async () => ({ code: gitConfigured ? 0 : 1, stdout: "", stderr: "", killed: false }) } as never);
	let enabled: unknown = true;
	const ctx = { cwd: ".", sessionManager: { getBranch: () => [{ type: "custom", customType: "plan-mode-state", data: { enabled } }] } };
	const dispatch = async (toolName: string, input = {}, parentToolCallId?: string) => {
		const result = await handlers.tool_call({ toolName, input, parentToolCallId }, ctx);
		if (!result?.block) childExecutions++;
		return result;
	};
	for (const name of ["write", "edit", "Agent", "SubagentWorkflow", "steer_subagent", "mcp__aven__add_note", "mcp__context7__resolve_library_id", "preview_export"]) {
		assert.equal((await dispatch(name, {}, "parent")).block, true);
	}
	assert.equal((await dispatch("bash", { command: "npm test" })).block, true);
	assert.equal(childExecutions, 0);
	assert.equal((await handlers.user_bash({ command: "mv sentinel other", cwd: "." }, ctx)).result.exitCode, 1);
	for (const name of ["read", "find", "grep", "ls", "codemode", "tool_search", "plan_mode_complete"]) {
		assert.equal(await dispatch(name), undefined);
	}
	assert.equal((await dispatch("plan_mode_complete", {}, "parent")).block, true);
	assert.equal((await dispatch("plan_mode_question")).block, true);
	assert.equal(await dispatch("mcp__context7__query_docs", {}, "parent"), undefined);
	tools.push({ name: "read", sourceInfo: { source: "extension", path: "test:read" } });
	assert.equal((await dispatch("read")).block, true);
	tools.pop();
	const status = { command: "git --no-optional-locks --no-pager status -sb" };
	assert.equal(await dispatch("bash", status), undefined);
	gitConfigured = true;
	assert.equal((await dispatch("bash", status)).block, true);
	enabled = null;
	assert.equal((await dispatch("edit")).block, true);
	enabled = false;
	assert.equal(await dispatch("edit"), undefined);
});
