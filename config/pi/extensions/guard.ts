// @ts-nocheck -- Pi host packages are injected at runtime, not present in the repo tree.
// Small local guard: masks high-confidence credentials before the model sees them
// and advises (never blocks) destructive shell commands.

import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { redactContentBlock, redactMessages } from "./lib/redact.ts";
import { classifyDestructive, type DestructiveAdvice } from "./lib/destructive.ts";

type Settings = { guard?: { enabled?: boolean; maskCredentials?: boolean; adviseDestructive?: boolean } };

function settingsOf(pi: ExtensionAPI): Required<NonNullable<Settings["guard"]>> {
	const value = (pi.getSettings() as Settings).guard ?? {};
	return {
		enabled: value.enabled !== false,
		maskCredentials: value.maskCredentials !== false,
		adviseDestructive: value.adviseDestructive !== false,
	};
}

export default function guard(pi: ExtensionAPI) {
	const pendingAdvice = new Map<string, DestructiveAdvice>();

	pi.registerCommand("guard", {
		description: "Show the local guard status (credential masking and destructive-command advice)",
		handler: async (_args, ctx) => {
			const config = settingsOf(pi);
			const status = [
				`guard: ${config.enabled ? "on" : "off"}`,
				`credential masking: ${config.enabled && config.maskCredentials ? "on" : "off"}`,
				`destructive advice: ${config.enabled && config.adviseDestructive ? "on (never blocks)" : "off"}`,
				`observed advisories this session: ${pendingAdvice.size}`,
			].join("\n");
			ctx.ui.notify(status, "info");
		},
	});

	pi.on("context", async (event) => {
		const config = settingsOf(pi);
		if (!config.enabled || !config.maskCredentials) return;
		const result = redactMessages(event.messages as unknown[]);
		if (result.count > 0) return { messages: result.messages };
	});

	pi.on("tool_result", async (event) => {
		const config = settingsOf(pi);
		if (!config.enabled) return;
		const advice = pendingAdvice.get(event.toolCallId);
		let content = Array.isArray(event.content) ? [...event.content] : event.content;
		let changed = false;
		if (config.maskCredentials && Array.isArray(content)) {
			content = content.map((block) => {
				const result = redactContentBlock(block);
				if (result.count > 0) changed = true;
				return result.value;
			});
		}
		if (advice) {
			pendingAdvice.delete(event.toolCallId);
			const text = `[guard advise] ${advice.title}: ${advice.advice}`;
			content = Array.isArray(content) ? [...content, { type: "text", text }] : [{ type: "text", text }];
			changed = true;
		}
		if (!changed) return;
		return { content };
	});

	pi.on("tool_call", async (event, ctx) => {
		const config = settingsOf(pi);
		if (!config.enabled || !config.adviseDestructive) return;
		if (event.toolName !== "bash" && event.toolName !== "powershell") return;
		const input = event.input as { command?: unknown } | undefined;
		const command = typeof input?.command === "string" ? input.command : "";
		const advice = classifyDestructive(command);
		if (!advice) return;
		pendingAdvice.set(event.toolCallId, advice);
		try {
			ctx.ui.notify(`guard: ${advice.title} — ${advice.advice}`, "warning");
		} catch {
			// A missing UI must not affect command execution.
		}
	});

	pi.on("tool_execution_end", async (event) => {
		pendingAdvice.delete(event.toolCallId);
	});
}
