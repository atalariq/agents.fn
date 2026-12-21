// @ts-nocheck -- Pi host packages are injected at runtime, not present in the repo tree.
// Adapted in-house from pi-away (MIT); see licenses/pi-away.LICENSE.
import type { AgentMessage } from "@earendil-works/pi-agent-core";
import { normalizeContext } from "@earendil-works/pi-ai";
import { convertToLlm, type ExtensionAPI, type ExtensionContext } from "@earendil-works/pi-coding-agent";
import { visibleWidth, wrapTextWithAnsi } from "@earendil-works/pi-tui";

import { redactMessages } from "./lib/redact.ts";
import { recordSideCallUsage } from "./lib/usage.ts";
import { setWidgetInOrder } from "./lib/widgets.ts";

const PROMPT = `[Recap mode] The user stepped away from this session and is coming back to it. In one or two plain sentences, at most 40 words, recap where things stand: what was being worked on, what got done and what is next or waiting on them. Plain text without markdown, no preamble, in the user's language.`;
const DELAY_MS = 3 * 60_000;
const MIN_TURNS = 3;

export default function (pi: ExtensionAPI) {
	let timer: ReturnType<typeof setTimeout> | undefined;
	let pending: AbortController | undefined;
	let requestId = 0;

	const show = (ctx: ExtensionContext, recap: string | undefined) =>
		setWidgetInOrder(
			ctx.ui,
			"recap",
			recap
				? (_tui, theme) => ({
						invalidate() {},
						render(width: number) {
							const label = "※ recap: ";
							const indent = visibleWidth(label);
							return [
								"",
								...wrapTextWithAnsi(recap, Math.max(10, width - indent - 1)).map((line, i) =>
									theme.fg("dim", (i === 0 ? label : " ".repeat(indent)) + line),
								),
							];
						},
					})
				: undefined,
		);

	const cancel = () => {
		clearTimeout(timer);
		timer = undefined;
		pending?.abort();
		pending = undefined;
		requestId++;
	};

	// Opt-in via settings away.auto; /recap still works on demand.
	const autoEnabled = () => (pi.getSettings() as { away?: { auto?: unknown } }).away?.auto === true;

	async function recap(ctx: ExtensionContext): Promise<{ text?: string; valid: boolean }> {
		if (!ctx.model) return { valid: false };
		pending?.abort();
		const controller = new AbortController();
		pending = controller;
		const mine = ++requestId;
		const level = pi.getThinkingLevel();
		const ask: AgentMessage = { role: "user", content: [{ type: "text", text: PROMPT }], timestamp: Date.now() };
		const projection = ctx.sessionManager.buildSessionProjection().messages;
		const safeMessages = redactMessages([...projection, ask]).messages;
		try {
			const answer = await ctx.modelRegistry
				.streamSimple(ctx.model, normalizeContext({ messages: convertToLlm(safeMessages as AgentMessage[]) }), {
					reasoning: ctx.model.reasoning && level !== "off" ? level : undefined,
					maxTokens: 2000,
					sessionId: ctx.sessionManager.getSessionId(),
					signal: controller.signal,
				})
				.result();
			recordSideCallUsage(pi, "away", answer, ctx.model, "auto reply");
			if (controller.signal.aborted || mine !== requestId || answer.stopReason !== "stop") return { valid: false };
			const text = answer.content.map((part) => (part.type === "text" ? part.text : "")).join("");
			return { text: text.replace(/`/g, "").replace(/\s+/g, " ").trim() || undefined, valid: true };
		} catch {
			return { valid: false };
		} finally {
			if (pending === controller) pending = undefined;
		}
	}

	const reset = async (_event: unknown, ctx: ExtensionContext) => {
		cancel();
		if (ctx.mode === "tui") show(ctx, undefined);
	};
	pi.on("agent_start", reset);
	pi.on("session_start", reset);
	pi.on("session_tree", reset);
	pi.on("session_shutdown", async () => cancel());

	pi.on("agent_end", async (event, ctx) => {
		if (!autoEnabled()) return;
		const reply = event.messages.at(-1);
		if (ctx.mode !== "tui" || reply?.role !== "assistant" || reply.stopReason !== "stop") return;
		const turns = ctx.sessionManager.getBranch().filter((e) => e.type === "message" && e.message.role === "user").length;
		if (turns < MIN_TURNS) return;
		clearTimeout(timer);
		timer = setTimeout(async () => {
			timer = undefined;
			const result = await recap(ctx);
			if (!result.valid) return;
			show(ctx, result.text);
		}, DELAY_MS);
	});

	pi.registerCommand("recap", {
		description: "Recap where this session stands",
		handler: async (_args, ctx) => {
			show(ctx, "…");
			await ctx.waitForIdle();
			clearTimeout(timer);
			timer = undefined;
			const result = await recap(ctx);
			if (!result.valid) return;
			show(ctx, result.text);
			if (!result.text) ctx.ui.notify("Couldn't write a recap", "warning");
		},
	});
}
