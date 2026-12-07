/**
 * `atalariq/auto` — route Pi requests by stage, not by vibes.
 *
 * The policy lives in `router-policy.ts` so it can be tested without a model.
 * This file only translates Pi's request into those signals and resolves the
 * physical model. The footer already shows `auto • high → <model> • <level>`,
 * so no extra route display is needed.
 */

import type { ExtensionAPI, ExtensionContext, ModelRoute, ModelRouteRequest } from "@earendil-works/pi-coding-agent";
import { chooseRoute, classifyTurn, type Stage, type ThinkingLevel } from "../lib/router-policy.ts";

const PROVIDER = "atalariq";
const CHEAP = { provider: "opencode-go", id: "deepseek-v4.1-flash" } as const;
const FRONTIER = { provider: "openai", id: "gpt-5.6-sol" } as const;

interface RouterState {
	stage: Stage;
	heavy: boolean;
	/** One downgrade notice per session branch, not one per request. */
	notified?: boolean;
}

type Route = ModelRouteRequest<RouterState>;

/** Plan mode stores its state as a custom entry on the branch Pi trusts. */
function planModeEnabled(ctx: ExtensionContext): boolean {
	for (const entry of ctx.sessionManager.getBranch()) {
		if (entry.type !== "custom" || entry.customType !== "plan-mode-state") continue;
		const data = entry.data as { enabled?: unknown } | undefined;
		return data?.enabled === true;
	}
	return false;
}

/** The owner's own message. Tool results and file contents never enter here. */
function lastUserText(messages: Route["messages"]): string {
	const message = messages.filter((item) => item.role === "user").at(-1);
	const content = message && "content" in message ? message.content : undefined;
	if (typeof content === "string") return content;
	if (!Array.isArray(content)) return "";
	return content
		.flatMap((block) => (block.type === "text" ? [block.text] : []))
		.join("\n");
}

function resolve(ctx: ExtensionContext, ref: { provider: string; id: string }) {
	const model = ctx.modelRegistry.find(ref.provider, ref.id);
	if (!model) return undefined;
	return ctx.modelRegistry.hasConfiguredAuth(model) ? model : undefined;
}

function routeTo(model: unknown, thinkingLevel: ThinkingLevel, state: RouterState): ModelRoute<RouterState> {
	return { model: model as ModelRoute<RouterState>["model"], thinkingLevel, state };
}

export default function router(pi: ExtensionAPI) {
	pi.registerVirtualModel<RouterState>({
		provider: PROVIDER,
		id: "auto",
		name: "Auto (cheap by default)",
		thinkingLevels: ["low", "medium", "high"],
		route(request, ctx) {
			const state: RouterState = request.state ?? { stage: "implement", heavy: false };

			// Auxiliary work — summaries, compaction, extension calls — is never
			// worth a frontier model.
			if (request.reason === "direct") {
				const cheap = resolve(ctx, CHEAP);
				if (!cheap) throw new Error(`Routing failed: ${CHEAP.provider}/${CHEAP.id} is not available.`);
				return routeTo(cheap, "low", state);
			}

			// Keep the turn on the model that started it: tool follow-ups and
			// retries stay where the prompt cache and thinking signatures are.
			const sticky = request.failed ?? request.previous;
			if (request.reason !== "user" && sticky) {
				return routeTo(sticky.model, (sticky.thinkingLevel ?? "medium") as ThinkingLevel, state);
			}

			const turn = classifyTurn({
				planMode: planModeEnabled(ctx),
				userText: lastUserText(request.messages),
			});
			const choice = chooseRoute({
				stage: turn.stage,
				heavy: turn.heavy,
				frontierAvailable: resolve(ctx, FRONTIER) !== undefined,
				selectedLevel: request.thinkingLevel as ThinkingLevel,
			});

			const nextState: RouterState = { stage: turn.stage, heavy: turn.heavy, notified: state.notified };

			if (choice.tier === "frontier") {
				const frontier = resolve(ctx, FRONTIER);
				if (!frontier) {
					// chooseRoute already refused, so this only guards a race.
					throw new Error(`Routing failed: ${FRONTIER.provider}/${FRONTIER.id} is not available.`);
				}
				return routeTo(frontier, choice.level, nextState);
			}

			if (choice.downgraded && !nextState.notified) {
				nextState.notified = true;
				if (typeof ctx.ui?.notify === "function") {
					ctx.ui.notify(
						`Frontier model unavailable; staying on ${CHEAP.provider}/${CHEAP.id} at ${choice.level}.`,
						"warning",
					);
				}
			}

			const cheap = resolve(ctx, CHEAP);
			if (!cheap) {
				throw new Error(
					`Routing failed: neither ${FRONTIER.provider}/${FRONTIER.id} nor ${CHEAP.provider}/${CHEAP.id} is available.`,
				);
			}
			return routeTo(cheap, choice.level, nextState);
		},
	});
}
