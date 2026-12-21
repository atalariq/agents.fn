// @ts-nocheck -- Pi host packages are injected at runtime, not present in the repo tree.
// Local /analytics dashboard. Uses Pi's own TUI components instead of pi-tui-kit.
import type { ExtensionCommandContext } from "@earendil-works/pi-coding-agent";
import { Key, matchesKey, wrapTextWithAnsi } from "@earendil-works/pi-tui";
import type { ClearAnalyticsResult } from "./storage/files.ts";
import type { AnalyticsSnapshot, TimeRange, TimeRangeId } from "./storage/queries.ts";
import { resolveTimeRange } from "./storage/queries.ts";

export type AnalyticsLoadResult =
	| { kind: "ready"; snapshot: AnalyticsSnapshot }
	| { kind: "unavailable"; message: string };

export interface AnalyticsMenuDataSource {
	path: string;
	load(range: TimeRange, signal: AbortSignal): Promise<AnalyticsLoadResult>;
	clearAll(signal: AbortSignal): Promise<ClearAnalyticsResult>;
}

const RANGE_IDS: readonly TimeRangeId[] = ["today", "7d", "30d", "all"];
const RANGE_LABELS: Record<TimeRangeId, string> = {
	today: "Today",
	"7d": "Last 7 days",
	"30d": "Last 30 days",
	all: "All time",
};
const PAGE_LABELS = ["Overview", "Skills", "Tools", "Reliability", "Responses", "Data"] as const;

function metric(label: string, value: number | string): string {
	return `${label.padEnd(28)} ${value}`;
}

function pct(value: number): string {
	return `${(value * 100).toFixed(1)}%`;
}

function overviewLines(snapshot: AnalyticsSnapshot): string[] {
	const s = snapshot.overview;
	if (s.responseCycles === 0) {
		return [
			"No analytics yet.",
			"Collection is active. Complete one Pi response cycle, then open /analytics again.",
		];
	}
	const r = snapshot.reliability;
	return [
		metric("Response cycles", s.responseCycles),
		metric("LLM calls", s.llmCalls),
		metric("Calls per response", `${s.callsPerResponse.toFixed(2)} · P95 ${s.p95CallsPerResponse}`),
		metric("Tool calls", s.toolCalls),
		metric("Tool errors", s.toolErrors),
		metric("Skill activations", s.skillActivations),
		metric("Provider errors", s.providerErrors),
		metric("Recovered errors", s.recoveredErrors),
		"",
		`HTTP 429: ${r.http429} · HTTP 5xx: ${r.http5xx} · terminal: ${r.terminal}`,
	];
}

function skillLines(snapshot: AnalyticsSnapshot): string[] {
	if (!snapshot.skills.length) return ["No skill activations in this range."];
	return snapshot.skills.map((skill) => {
		const models = skill.models.map((m) => `${m.provider ?? "?"}/${m.model ?? "?"}`).join(", ");
		const share = skill.count ? pct(skill.userInitiated / skill.count) : "0.0%";
		return `${skill.name} · ${skill.count} · user ${skill.userInitiated} (${share}) · model ${skill.modelInitiated}${models ? ` · ${models}` : ""}`;
	});
}

function toolLines(snapshot: AnalyticsSnapshot): string[] {
	if (!snapshot.tools.length) return ["No tool calls in this range."];
	return snapshot.tools.map((tool) => {
		const avg = Math.round(tool.averageDurationMs);
		return `${tool.name} · ${tool.count} calls · ${tool.errors} errors · avg ${avg}ms`;
	});
}

function reliabilityLines(snapshot: AnalyticsSnapshot): string[] {
	const r = snapshot.reliability;
	const cats = Object.entries(r.categories).filter(([, count]) => count > 0);
	return [
		`HTTP 429: ${r.http429}`,
		`HTTP 5xx: ${r.http5xx}`,
		`Recovered: ${r.recovered}`,
		`Terminal: ${r.terminal}`,
		"",
		...cats.map(([name, count]) => `${name}: ${count}`),
	];
}

function responseLines(snapshot: AnalyticsSnapshot): string[] {
	const r = snapshot.responses;
	return [
		metric("Response cycles", r.count),
		metric("LLM calls", r.llmCalls),
		metric("Average calls", r.average.toFixed(2)),
		metric("Median calls", r.median.toFixed(2)),
		metric("P95 calls", r.p95),
		metric("Max calls", r.maximum),
		"",
		`Distribution: 1=${r.distribution.one} · 2-3=${r.distribution.twoToThree} · 4-6=${r.distribution.fourToSix} · 7+=${r.distribution.sevenPlus}`,
		"",
		...(r.models.length ? r.models.map((m) => `${m.provider ?? "?"}/${m.model ?? "?"}${m.responseModel ? ` -> ${m.responseModel}` : ""} · ${m.count}`) : ["No model calls in this range."]),
	];
}

function bodyLines(page: number, result: AnalyticsLoadResult): string[] {
	if (result.kind === "unavailable") return [result.message];
	const snapshot = result.snapshot;
	switch (page) {
		case 0: return overviewLines(snapshot);
		case 1: return skillLines(snapshot);
		case 2: return toolLines(snapshot);
		case 3: return reliabilityLines(snapshot);
		case 4: return responseLines(snapshot);
		case 5: return ["Storage:", "Local content-free JSONL. No prompts, responses, paths, or credentials are stored."];
		default: return [];
	}
}

export async function showAnalyticsMenu(
	ctx: ExtensionCommandContext,
	source: AnalyticsMenuDataSource,
	options: { signal: AbortSignal; isCurrent: () => boolean },
): Promise<void> {
	if (options.signal.aborted || !options.isCurrent()) return;
	let rangeIndex = 1;
	let pageIndex = 0;
	let scroll = 0;
	let result: AnalyticsLoadResult | undefined;
	let loading = true;
	let generation = 0;
	let render: (() => void) | undefined;
	const signal = options.signal;

	const loadRange = async (): Promise<void> => {
		const mine = ++generation;
		loading = true;
		render?.();
		try {
			const loaded = await source.load(resolveTimeRange(RANGE_IDS[rangeIndex]!, Date.now()), signal);
			if (mine !== generation || signal.aborted) return;
			result = loaded;
		} catch (error) {
			if (mine !== generation || signal.aborted) return;
			result = { kind: "unavailable", message: error instanceof Error ? error.message : "Analytics query failed." };
		} finally {
			if (mine === generation) { loading = false; render?.(); }
		}
	};

	const action = await ctx.ui.custom<string>((tui, theme, _kb, done) => {
		render = () => tui.requestRender();
		void loadRange();
		let bodyHeight = 0;
		return {
			invalidate() {},
			handleInput(data: string) {
				if (matchesKey(data, Key.escape) || matchesKey(data, Key.ctrl("c")) || data === "q") return done("close");
				if (data === "c" && pageIndex === PAGE_LABELS.length - 1 && result?.kind === "ready") return done("clear");
				if (matchesKey(data, Key.tab)) { pageIndex = (pageIndex + 1) % PAGE_LABELS.length; scroll = 0; tui.requestRender(); return; }
				if (matchesKey(data, Key.left)) { rangeIndex = (rangeIndex + RANGE_IDS.length - 1) % RANGE_IDS.length; scroll = 0; void loadRange(); return; }
				if (matchesKey(data, Key.right)) { rangeIndex = (rangeIndex + 1) % RANGE_IDS.length; scroll = 0; void loadRange(); return; }
				if (matchesKey(data, Key.up)) { scroll = Math.max(0, scroll - 1); tui.requestRender(); return; }
				if (matchesKey(data, Key.down)) { scroll += 1; tui.requestRender(); return; }
				if (matchesKey(data, Key.pageUp)) { scroll = Math.max(0, scroll - Math.max(1, bodyHeight - 2)); tui.requestRender(); return; }
				if (matchesKey(data, Key.pageDown)) { scroll += Math.max(1, bodyHeight - 2); tui.requestRender(); return; }
				if (data >= "1" && data <= "4") { rangeIndex = Number(data) - 1; scroll = 0; void loadRange(); }
			},
			render(width: number) {
				const inner = Math.max(10, width - 2);
				const lines: string[] = [];
				const title = `Analytics · ${RANGE_LABELS[RANGE_IDS[rangeIndex]!]} · ${PAGE_LABELS[pageIndex]}`;
				lines.push(theme.fg("toolTitle", theme.bold(title)));
				const clearHint = pageIndex === PAGE_LABELS.length - 1 && result?.kind === "ready" ? " · c clear" : "";
				lines.push(theme.fg("dim", `Tab view · ←/→ or 1234 range · ↑/↓ scroll${clearHint} · q close`));
				lines.push("");
				if (loading) { lines.push(theme.fg("dim", "Loading local analytics…")); return lines.map((line) => line.slice(0, width)); }
				const body = result ? bodyLines(pageIndex, result) : ["No data loaded."];
				if (pageIndex === PAGE_LABELS.length - 1) body.push("", `Path: ${source.path}`);
				const wrapped = body.flatMap((line) => line ? wrapTextWithAnsi(line, inner) : [""]);
				const pageSize = Math.max(5, Math.floor((process.stdout.rows ?? 24) * 0.7) - 4);
				bodyHeight = Math.min(wrapped.length, pageSize);
				const maxScroll = Math.max(0, wrapped.length - pageSize);
				if (scroll > maxScroll) scroll = maxScroll;
				const shown = wrapped.slice(scroll, scroll + pageSize);
				for (const line of shown) lines.push(theme.fg("toolOutput", line));
				if (wrapped.length > pageSize) lines.push(theme.fg("dim", `↑↓ ${scroll + 1}–${scroll + shown.length} of ${wrapped.length}`));
				return lines.map((line) => line.slice(0, width));
			},
		};
	}, { signal, isCurrent: options.isCurrent });
	generation++;
	if (signal.aborted || !options.isCurrent()) return;
	if (action === "clear") {
		if (result?.kind !== "ready") {
			ctx.ui.notify("Analytics storage is unavailable; nothing was cleared.", "error");
			return;
		}
		const confirmed = await ctx.ui.confirm("Clear analytics data?", `Delete all local analytics history from ${source.path}?`);
		if (!confirmed || signal.aborted) return;
		try {
			const cleared = await source.clearAll(signal);
			ctx.ui.notify(cleared.cleanupIncomplete ? "Analytics cleared; some old files are still in use by another Pi process." : "Analytics cleared.", cleared.cleanupIncomplete ? "warning" : "info");
		} catch (error) {
			ctx.ui.notify(`Analytics clear failed: ${error instanceof Error ? error.message : String(error)}`, "error");
		}
	}
}
