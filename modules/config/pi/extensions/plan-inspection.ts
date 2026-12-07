import { readFileSync } from "node:fs";
import type { ExtensionAPI, ExtensionContext } from "@earendil-works/pi-coding-agent";
import { planShell } from "../lib/plan-shell.ts";
import { planMode } from "../lib/plan-state.ts";

const { defaultPlanTools } = JSON.parse(readFileSync(new URL("../lib/pi-plan-mode.json", import.meta.url), "utf8")) as { defaultPlanTools: string[] };
const builtinPaths: Record<string, string> = {
	codemode: "builtin:codemode",
	tool_search: "builtin:tool-search",
};
const helpers = new Set(["plan_mode_question", "plan_mode_complete"]);
const nixLookup = new Set(["search", "info", "stats", "browse", "channels", "cache"]);

function restricted(ctx: ExtensionContext) {
	try {
		return planMode(ctx.sessionManager?.getBranch()) !== "normal";
	} catch {
		return true;
	}
}

export default function (pi: ExtensionAPI) {
	async function shellDenial(command: unknown, cwd: string, signal?: AbortSignal) {
		const parsed = planShell(command, Boolean(process.env.RIPGREP_CONFIG_PATH));
		if (!parsed) return "Plan permits only reviewed shell inspections (use rg --no-config if configured).";
		if (parsed.git) {
			const checks = parsed.worktree ? "core\\.fsmonitor|filter\\.|" : "";
			const result = await pi.exec("git", ["config", "--get-regexp", `^(${checks}log\\.showsignature|extensions\\.partialclone|remote\\..*\\.promisor)`], { cwd, signal, timeout: 2000 });
			if (result.killed || result.code !== 1 || result.stdout || result.stderr) return "Plan cannot verify this Git inspection. Try git --no-optional-locks --no-pager log --oneline -5.";
		}
	}

	pi.on("tool_call", async (event, ctx) => {
		if (!restricted(ctx)) return;
		const matching = pi.getAllTools().filter((t) => t.name === event.toolName);
		const source = matching.length === 1 ? matching[0]?.sourceInfo : undefined;
		if (helpers.has(event.toolName)) {
			if (source?.source === "npm:@narumitw/pi-plan-mode@0.63.1" && source.origin === "package" && !event.parentToolCallId) return;
			return { block: true, reason: "Only the pinned Plan helper may run, directly." };
		}
		const expectedPath = event.toolName.startsWith("mcp__") ? "builtin:mcp" :
			(builtinPaths[event.toolName] ?? `builtin:${event.toolName}`);
		if (!defaultPlanTools.includes(event.toolName) || source?.source !== "builtin" || source.path !== expectedPath) {
			return { block: true, reason: "Tool is outside the reviewed Plan inspection policy. Use a fresh Plan workflow with the current defaults." };
		}
		if (event.toolName === "mcp__mcp_nixos__nix" && !nixLookup.has(String(event.input.action))) {
			return { block: true, reason: "Plan only permits public Nix lookups; local store and flake inspection are not admitted through MCP." };
		}
		if (event.toolName === "bash") {
			const reason = await shellDenial(event.input.command, ctx.cwd, ctx.signal);
			if (reason) return { block: true, reason };
		}
	});

	pi.on("user_bash", async (event, ctx) => {
		if (!restricted(ctx)) return;
		const reason = await shellDenial(event.command, event.cwd, ctx.signal);
		if (reason) return { result: { output: reason, exitCode: 1, cancelled: false, truncated: false } };
	});
}
