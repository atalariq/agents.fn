import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { CHEAP, FRONTIER, chooseCheapEffort } from "../lib/router-policy.ts";

export default function router(pi: ExtensionAPI) {
	pi.registerVirtualModel<{ notified: boolean }>({
		provider: "atalariq",
		id: "auto",
		name: "Auto (cheap only)",
		thinkingLevels: ["low", "medium", "high"],
		route(request, ctx) {
			const model = ctx.modelRegistry.find(CHEAP.provider, CHEAP.id);
			if (!model || model.provider !== CHEAP.provider || model.id !== CHEAP.id || !ctx.modelRegistry.hasConfiguredAuth(model)) {
				throw new Error(`Routing stopped: ${CHEAP.provider}/${CHEAP.id} is not configured; no provider fallback.`);
			}

			// Pi's route hook cannot attest both explicit owner intent and the active read-only policy.
			const notify = request.reason !== "direct" && request.thinkingLevel === "high" && !request.state?.notified;
			if (notify) ctx.ui?.notify(`Auto stays on ${CHEAP.id} at medium. Select ${FRONTIER.provider}/${FRONTIER.id} explicitly for frontier work.`, "warning");
			return {
				model,
				thinkingLevel: chooseCheapEffort(request.reason, request.thinkingLevel),
				state: notify ? { notified: true } : request.state,
			};
		},
	});
}
