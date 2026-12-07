import assert from "node:assert/strict";
import test from "node:test";
import { pathToFileURL } from "node:url";
import { planMode } from "../modules/config/pi/extensions/lib/plan-state.ts";

const mode = (enabled: unknown) => ({ type: "custom", customType: "plan-mode-state", data: { enabled } });

test("the active branch's latest Plan snapshot wins across toggles and forks", () => {
	const parent = [mode(true), mode(false)];
	assert.equal(planMode([...parent, mode(true)]), "plan");
	assert.equal(planMode(parent), "normal");
	assert.equal(planMode(parent.slice(0, 1)), "plan");
	assert.equal(planMode([...parent, { type: "message", data: "plan is active" }]), "normal");
	assert.equal(planMode([]), "normal");
});

test("an unreadable state never enables rewrites", () => {
	assert.equal(planMode(undefined), "unknown");
	assert.equal(planMode([mode(false), mode("true")]), "unknown");
});

const hook = process.env.RTK_PI_HOOK;
test("the generated hook preserves Bash input in Plan and still rewrites in Normal", { skip: !hook }, async () => {
	const { default: register } = await import(pathToFileURL(hook!).href);
	let call!: (event: unknown, ctx: unknown) => Promise<void>;
	const seen: string[] = [];
	await register({
		on(event: string, handler: typeof call) { if (event === "tool_call") call = handler; },
		async exec(_bin: string, args: string[]) {
			if (args[0] === "--version") return { code: 0, stdout: "rtk 1.3.0" };
			seen.push(args[2]);
			return { code: 0, stdout: `rtk ${args[2]}` };
		},
	});
	const inspect = async (command: string, branch: ReturnType<typeof mode>[], nested = false) => {
		const input = { command };
		await call({ toolName: "bash", input, parentToolCallId: nested ? "parent" : undefined }, {
			sessionManager: { getBranch: () => branch },
		});
		return input.command;
	};
	for (const command of ["ls", "rg name src", "git status --short", "rm example", "git push origin main"]) {
		assert.equal(await inspect(command, [mode(false), mode(true)]), command);
		assert.equal(await inspect(command, [mode(true)], true), command);
	}
	assert.equal(await inspect("ls", [mode(false), mode(undefined)]), "ls");
	assert.deepEqual(seen, []);
	assert.equal(await inspect("ls", [mode(true), mode(false)]), "rtk ls");
	assert.equal(await inspect("ls", []), "rtk ls");
});
