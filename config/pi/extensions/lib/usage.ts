// Side model calls run outside Pi's transcript, so their usage has to be appended explicitly.

export interface SideCallAnswer {
	provider?: string;
	model?: string;
	usage?: unknown;
}

export interface UsageSink {
	appendUsage?: (record: { kind: string; provider: string; model: string; usage: unknown; note?: string }) => void;
}

export function recordSideCallUsage(
	sink: UsageSink,
	kind: string,
	answer: SideCallAnswer,
	fallback: { provider?: string; id?: string },
	note?: string,
): void {
	if (!answer.usage || typeof sink.appendUsage !== "function") return;
	try {
		sink.appendUsage({
			kind,
			provider: answer.provider ?? fallback.provider ?? "unknown",
			model: answer.model ?? fallback.id ?? "unknown",
			usage: answer.usage,
			...(note ? { note } : {}),
		});
	} catch {
		// Usage accounting is best effort and must not change the extension's behavior.
	}
}
