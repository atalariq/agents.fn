// @ts-nocheck -- Pi host packages are injected at runtime, not present in the repo tree.
// Adapted in-house from pi-heads-up (MIT); see licenses/pi-heads-up.LICENSE.
import type { AgentMessage } from "@earendil-works/pi-agent-core";
import { normalizeContext } from "@earendil-works/pi-ai";
import { convertToLlm, type ExtensionAPI, type ExtensionContext } from "@earendil-works/pi-coding-agent";
import { visibleWidth, wrapTextWithAnsi } from "@earendil-works/pi-tui";
import { redactMessages } from "./lib/redact.ts";
import { recordSideCallUsage } from "./lib/usage.ts";

import { setWidgetInOrder } from "./lib/widgets.ts";

const PROMPT = `[Heads-up mode] Look back at the last task in this conversation. Is there one thing the user should know because it changes what they should do next, and that they could easily have missed? For example a claim in the last reply that wasn't actually checked, a result that looks wrong, a tradeoff made without saying so, or a change beyond what they asked for. Don't flag general caveats or uncertainty that comes with the work, such as small samples, single runs or untested edge cases, unless it makes a stated conclusion unreliable. Leave out anything the last reply already says clearly, and anything minor. Most tasks need no heads-up. If there is such a thing, describe it in one or two plain sentences, at most 40 words, without markdown, in the user's language. Otherwise reply with exactly: NONE`;
// A quick question doesn't need a second look, only real work does
const MIN_TOOL_CALLS = 3;
const LABEL = "✦ heads-up: ";

export default function (pi: ExtensionAPI) {
	let pending: AbortController | undefined;
	let lastRequest: AgentMessage[] = [];

	// The label in the warning color, and the note in a softer color than pi's reply, wrapped to line up after the label.
	// A blank line above keeps it apart from other widgets, such as pi-polish's turn summary
	const show = (ctx: ExtensionContext, note: string | undefined) =>
		setWidgetInOrder(
			ctx.ui,
			"heads-up",
			note
				? (_tui, theme) => ({
						invalidate() {},
						render(width: number) {
							const indent = visibleWidth(LABEL);
							return [
								"",
								...wrapTextWithAnsi(note, Math.max(10, width - indent - 1)).map(
									(line, i) => (i === 0 ? theme.fg("warning", LABEL) : " ".repeat(indent)) + theme.fg("muted", line),
								),
							];
						},
					})
				: undefined,
		);

	// A new run or a jump in the session tree makes the note out of date
	const reset = async (_event: unknown, ctx: ExtensionContext) => {
		pending?.abort();
		pending = undefined;
		if (ctx.mode === "tui") show(ctx, undefined);
	};
	pi.on("agent_start", reset);
	pi.on("session_start", reset);
	pi.on("session_tree", reset);
	pi.on("session_shutdown", async () => {
		pending?.abort();
		pending = undefined;
	});

	// The messages pi last sent, so the second look starts with the same prefix and reuses its prompt cache
	pi.on("context_with_system", async (event) => {
		lastRequest = event.messages;
	});

	pi.on("agent_end", async (event, ctx) => {
		const reply = event.messages.at(-1);
		if (ctx.mode !== "tui" || !ctx.model || reply?.role !== "assistant" || reply.stopReason !== "stop") return;
		if (ctx.hasPendingMessages() || event.messages.filter((m) => m.role === "toolResult").length < MIN_TOOL_CALLS) return;
		// With "headsUp": { "send": true } in pi's settings.json, the note goes to Pi instead, once: its answer to a note gets no second look
		const send = (pi.getSettings() as { headsUp?: { send?: unknown } }).headsUp?.send === true;
		const first = event.messages.find((m) => m.role === "user");
		if (send && JSON.stringify(first?.content ?? "").includes(LABEL)) return;
		// While pi-goal-loop has a goal, its check after each run takes the place of the second look
		if ((globalThis as any)[Symbol.for("pi-goal-loop.active")]?.()) return;

		pending?.abort();
		const controller = new AbortController();
		pending = controller;
		const level = pi.getThinkingLevel();
		const model = ctx.model;
		const ask: AgentMessage = { role: "user", content: [{ type: "text", text: PROMPT }], timestamp: Date.now() };
		const safeMessages = redactMessages([...lastRequest, reply, ask]).messages;
		// Not awaited: pi keeps its working line up until every agent_end handler returns
		void (async () => {
			try {
				const answer = await ctx.modelRegistry
					.streamSimple(model, normalizeContext({ messages: convertToLlm(safeMessages as AgentMessage[]) }), {
						reasoning: model.reasoning && level !== "off" ? level : undefined,
						maxTokens: 2000,
						sessionId: ctx.sessionManager.getSessionId(),
						signal: controller.signal,
					})
					.result();
				recordSideCallUsage(pi, "heads-up", answer, model, "post-run second look");
				if (controller.signal.aborted || pending !== controller || answer.stopReason !== "stop") return;
				const note = answer.content
					.map((part) => (part.type === "text" ? part.text : ""))
					.join("")
					.replace(/`/g, "")
					.replace(/\s+/g, " ")
					.trim();
				if (!note || /^none\.?$/i.test(note)) return;
				if (pending !== controller) return;
				if (send) pi.sendUserMessage(LABEL + note);
				else show(ctx, note);
			} catch {
				// The note is optional, so failures stay quiet
			} finally {
				if (pending === controller) pending = undefined;
			}
		})();
	});
}
