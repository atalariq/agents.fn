export type PlanMode = "plan" | "normal" | "unknown";

type BranchEntry = { type: string; customType?: string; data?: unknown };

export function planMode(branch: readonly BranchEntry[] | undefined): PlanMode {
	if (!branch) return "unknown";
	const entry = branch.findLast((item) => item.type === "custom" && item.customType === "plan-mode-state");
	if (!entry) return "normal";
	const data = entry.data;
	if (typeof data !== "object" || data === null || !("enabled" in data)) return "unknown";
	if (data.enabled === true) return "plan";
	return data.enabled === false ? "normal" : "unknown";
}
