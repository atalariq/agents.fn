// @ts-nocheck -- Pi host packages are injected at runtime, not present in the repo tree.
// Compact tool-call renderer.
//
// Built-in tools get one summary line per call and result, with errors and
// edit/write previews always visible and ctrl+o expanding the full result.
// Tools owned by other extensions keep their own renderers so structured and
// rich output is not hidden. Untrusted terminal control sequences are stripped
// before styling; see tool-summary.ts and its tests.

import type { ExtensionAPI, Theme } from "@earendil-works/pi-coding-agent";
import { truncateToWidth, wrapTextWithAnsi } from "@earendil-works/pi-tui";
import { isCompactTool, summarizeResult, toolCallSummary, type PlainLine, type Tone } from "./tool-summary.ts";

function toneColor(tone: Tone): string {
	switch (tone) {
		case "error": return "error";
		case "success": return "success";
		case "warning": return "warning";
		case "diffAdded": return "toolDiffAdded";
		case "diffRemoved": return "toolDiffRemoved";
		case "diffContext": return "toolDiffContext";
		case "dim": return "dim";
		default: return "toolOutput";
	}
}

class CompactRow {
	private readonly theme: Theme;
	private readonly header: string;
	private readonly headerColor: string;
	private readonly body: PlainLine[];
	constructor(theme: Theme, header: string, headerColor: string, body: PlainLine[]) {
		this.theme = theme;
		this.header = header;
		this.headerColor = headerColor;
		this.body = body;
	}
	invalidate(): void {}
	render(width: number): string[] {
		const max = Math.max(10, width);
		const lines = [truncateToWidth(this.headerColor ? this.theme.fg(this.headerColor, this.header) : this.header, max, "…")];
		for (const row of this.body) {
			const color = toneColor(row.tone);
			for (const line of wrapTextWithAnsi(row.text, Math.max(8, max - 2))) {
				lines.push("  " + this.theme.fg(color, line));
			}
		}
		return lines.map((line) => truncateToWidth(line, max, "…"));
	}
}

function hasImage(result: unknown): boolean {
	return Array.isArray((result as { content?: unknown })?.content)
		&& ((result as { content: Array<{ type?: string }> }).content.some((block) => block?.type === "image"));
}

function statusSymbol(status: "ok" | "error" | "running"): string {
	return status === "error" ? "✗" : status === "running" ? "◐" : "✓";
}

function statusColor(status: "ok" | "error" | "running"): string {
	return status === "error" ? "error" : status === "running" ? "warning" : "success";
}

export function registerToolCalls(pi: ExtensionAPI): void {
	if (typeof (pi as { registerToolRenderer?: unknown }).registerToolRenderer !== "function") return;
	pi.registerToolRenderer((toolName: string, next: () => any) => {
		const native = next?.();
		// Structured/extension tools stay native; only compact the tools we know
		// thoroughly, or fall back to the compact row when no native renderer exists.
		if (!isCompactTool(toolName) && native) return native;

		return {
			renderCall(args: Record<string, unknown>, theme: Theme, context: any) {
				const call = toolCallSummary(toolName, args ?? {});
				const detail = call.detail ? theme.fg("dim", ` ${call.detail}`) : "";
				const color = context?.isError ? "error" : context?.isPartial ? "warning" : "toolTitle";
				const header = `${theme.fg(color, `${call.icon} ${call.label}`)}${detail}${context?.isPartial ? theme.fg("warning", " · running") : ""}`;
				return new CompactRow(theme, header, "", []);
			},
			renderResult(result: any, options: any, theme: Theme, context: any) {
				if (hasImage(result) && typeof native?.renderResult === "function") {
					return native.renderResult(result, { ...options, expanded: true }, theme, context);
				}
				const call = toolCallSummary(toolName, (context?.args ?? {}) as Record<string, unknown>);
				const summary = summarizeResult(toolName, result, {
					args: (context?.args ?? {}) as Record<string, unknown>,
					cwd: context?.cwd,
					isError: context?.isError,
					isPartial: options?.isPartial,
					durationMs: context?.durationMs,
				}, options?.expanded === true);
				const head = `${statusSymbol(summary.status)} ${call.label}${summary.summary && summary.summary !== "done" ? ` · ${summary.summary}` : ""}`;
				return new CompactRow(theme, head, statusColor(summary.status), summary.body);
			},
		};
	});
}
