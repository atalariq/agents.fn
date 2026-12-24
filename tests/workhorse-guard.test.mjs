import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

import workhorseGuard, {
	buildEditMismatchExcerpt,
	checkBroadTraversal,
	offloadLargeOutput,
} from "../config/pi/extensions/workhorse-guard.ts";

test("checkBroadTraversal blocks /, $HOME, and parent escapes while allowing workspace and /tmp", () => {
	const cwd = "/work/repo";
	const home = "/home/tester";

	assert.equal(checkBroadTraversal("find", { path: "/" }, cwd, home).blocked, true);
	assert.equal(checkBroadTraversal("ls", { path: "~" }, cwd, home).blocked, true);
	assert.equal(checkBroadTraversal("grep", { path: home }, cwd, home).blocked, true);
	assert.equal(checkBroadTraversal("find", { path: "../../etc" }, cwd, home).blocked, true);

	assert.equal(checkBroadTraversal("find", { path: "src" }, cwd, home).blocked, false);
	assert.equal(checkBroadTraversal("grep", { path: "/work/repo/tests" }, cwd, home).blocked, false);
	assert.equal(checkBroadTraversal("ls", { path: "/tmp/scratch" }, cwd, home).blocked, false);
	assert.equal(checkBroadTraversal("read", { path: "/etc/hosts" }, cwd, home).blocked, false);
});

test("buildEditMismatchExcerpt returns numbered lines around the closest match", () => {
	const dir = mkdtempSync(join(tmpdir(), "wg-edit-"));
	try {
		const file = join(dir, "sample.ts");
		const lines = Array.from({ length: 40 }, (_, i) => `export const line${i + 1} = ${i + 1};`);
		lines[24] = "export function targetHandler(input: string) { return input.trim(); }";
		writeFileSync(file, lines.join("\n"));

		const excerpt = buildEditMismatchExcerpt("sample.ts", "export function targetHandler(input: string)\n  wrong line", dir);
		assert.ok(excerpt);
		assert.match(excerpt, /25: export function targetHandler/);
		assert.match(excerpt, /lines \d+-\d+ of 40/);
	} finally {
		rmSync(dir, { recursive: true, force: true });
	}
});

test("offloadLargeOutput writes >16 KiB output outside repo with 0600 mode and keeps errors", () => {
	const dir = mkdtempSync(join(tmpdir(), "wg-offload-"));
	const repo = join(dir, "repo");
	const state = join(dir, "state");
	mkdirSync(repo);
	try {
		const small = offloadLargeOutput("bash", "short ok output", { stateDir: state, cwd: repo });
		assert.equal(small.offloaded, false);
		assert.equal(small.text, "short ok output");

		const body = [
			"START LOG",
			...Array.from({ length: 400 }, (_, i) => `info: step ${i} ${"x".repeat(45)}`),
			"ERROR: assertion failed at parser.ts:42",
			...Array.from({ length: 100 }, (_, i) => `tail: step ${i} ${"y".repeat(30)}`),
			"END LOG",
		].join("\n");

		const big = offloadLargeOutput("bash", body, { stateDir: state, cwd: repo });
		assert.equal(big.offloaded, true);
		assert.ok(big.path && big.path.startsWith(state));
		assert.equal(readFileSync(big.path, "utf8"), body);
		assert.equal(statSync(big.path).mode & 0o777, 0o600);
		assert.match(big.text, /START LOG/);
		assert.match(big.text, /ERROR: assertion failed at parser\.ts:42/);
		assert.match(big.text, /END LOG/);

		// Refuses to write inside the repository checkout
		const unsafe = offloadLargeOutput("bash", body, { stateDir: join(repo, ".offload"), cwd: repo });
		assert.equal(unsafe.offloaded, false);
	} finally {
		rmSync(dir, { recursive: true, force: true });
	}
});

test("workhorseGuard extension leaves healthy turns untouched and recovers edit mismatch", async () => {
	const dir = mkdtempSync(join(tmpdir(), "wg-ext-"));
	try {
		writeFileSync(join(dir, "a.txt"), "alpha\nbeta\ngamma\n");
		const handlers = new Map();
		const pi = { on: (name, fn) => handlers.set(name, fn) };
		workhorseGuard(pi);
		const ctx = { cwd: dir };

		// Healthy read turn -> undefined (zero mutation)
		const healthy = await handlers.get("tool_result")(
			{ toolName: "read", toolCallId: "c1", isError: false, content: [{ type: "text", text: "alpha" }] },
			ctx,
		);
		assert.equal(healthy, undefined);

		// Broad traversal blocked
		const blocked = await handlers.get("tool_call")(
			{ toolName: "find", toolCallId: "c2", input: { path: "/" } },
			ctx,
		);
		assert.equal(blocked?.block, true);

		// Failed edit mismatch gets current file excerpt appended
		await handlers.get("tool_call")(
			{ toolName: "edit", toolCallId: "c3", input: { path: "a.txt", oldText: "beta\nwrong" } },
			ctx,
		);
		const recovered = await handlers.get("tool_result")(
			{
				toolName: "edit",
				toolCallId: "c3",
				isError: true,
				content: [{ type: "text", text: "Could not find exact text in a.txt" }],
			},
			ctx,
		);
		assert.ok(recovered?.content?.length === 2);
		assert.match(recovered.content[1].text, /2: beta/);
	} finally {
		rmSync(dir, { recursive: true, force: true });
	}
});
