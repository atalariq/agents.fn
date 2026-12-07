export const CHEAP = { provider: "opencode-go", id: "deepseek-v4.1-flash" } as const;
export const FRONTIER = { provider: "openai", id: "gpt-6.2-sol" } as const;

export function chooseCheapEffort(reason: string, level: string | undefined): "low" | "medium" {
	return reason === "direct" || level === "low" ? "low" : "medium";
}
