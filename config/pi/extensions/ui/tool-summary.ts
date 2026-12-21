// Pure summaries for the compact tool renderer. Keeping this module free of Pi
// imports lets node --test cover the safety-critical behavior.

export type Tone = "output" | "dim" | "error" | "success" | "warning" | "diffAdded" | "diffRemoved" | "diffContext";

export interface PlainLine {
	text: string;
	tone: Tone;
}

export interface CallSummary {
	icon: string;
	label: string;
	detail: string;
}

export interface ResultSummary {
	status: "ok" | "error" | "running";
	summary: string;
	body: PlainLine[];
}

export interface ToolResultLike {
	content?: Array<{ type?: string; text?: string; mimeType?: string }>;
	details?: unknown;
}

export interface ResultContext {
	args?: Record<string, unknown>;
	cwd?: string;
	isError?: boolean;
	isPartial?: boolean;
	durationMs?: number;
}

const COMPACT_TOOLS = new Set([
	"read",
	"bash",
	"powershell",
	"edit",
	"write",
	"grep",
	"find",
	"ls",
	"codemode",
	"tool_search",
	"todo",
	"multi_grep",
	"ffgrep",
	"fffind",
	"fff-multi-grep",
]);

const DIFF_PREVIEW_LINES = 10;
const ERROR_PREVIEW_LINES = 8;
const NESTED_PREVIEW = 6;

const ANSI_RE = /\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\)|[()][A-Za-z0-9]|[@-_])/g;
const CONTROL_RE = /[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]/g;

export function isCompactTool(toolName: string): boolean {
	return COMPACT_TOOLS.has(toolName);
}

/** Strip terminal escape sequences and non-display controls before styling. */
export function sanitizeTerminal(text: string): string {
	return String(text ?? "")
		.replace(ANSI_RE, "")
		.replace(/\r\n?/g, "\n")
		.replace(CONTROL_RE, "")
		.replace(/\t/g, "    ");
}

export function sanitizeLine(text: string): string {
	return sanitizeTerminal(text).replace(/\n+/g, " ").trim();
}

function asString(value: unknown): string {
	if (typeof value === "string") return value;
	if (value === undefined || value === null) return "";
	if (Array.isArray(value)) return value.map(asString).filter(Boolean).join(" | ");
	return JSON.stringify(value);
}

function firstLine(text: string, max = 100): string {
	const line = sanitizeLine(text);
	return line.length > max ? `${line.slice(0, max - 1)}…` : line;
}

function rawToolCallSummary(toolName: string, args: Record<string, unknown> | undefined): CallSummary {
	const a = args ?? {};
	switch (toolName) {
		case "read": {
			const path = asString(a.file_path ?? a.path);
			const offset = a.offset !== undefined ? Number(a.offset) : undefined;
			const limit = a.limit !== undefined ? Number(a.limit) : undefined;
			const range = offset !== undefined || limit !== undefined
				? ` (${offset ?? 1}${limit !== undefined ? `..${(offset ?? 1) + limit}` : ""})`
				: "";
			return { icon: "▤", label: "Read", detail: `${path}${range}` };
		}
		case "bash":
		case "powershell":
			return { icon: "❯", label: toolName === "bash" ? "Bash" : "PowerShell", detail: firstLine(asString(a.command), 120) };
		case "edit":
			return { icon: "✎", label: "Edit", detail: asString(a.file_path ?? a.path) };
		case "write":
			return { icon: "✎", label: "Write", detail: asString(a.file_path ?? a.path) };
		case "grep":
		case "ffgrep": {
			const pattern = asString(a.pattern ?? a.query);
			const path = asString(a.path);
			return { icon: "⌕", label: toolName === "ffgrep" ? "FFF grep" : "Grep", detail: `${firstLine(pattern, 60)}${path ? ` in ${path}` : ""}` };
		}
		case "find":
		case "fffind": {
			const pattern = asString(a.pattern ?? a.query);
			const path = asString(a.path);
			return { icon: "⌕", label: toolName === "fffind" ? "FFF find" : "Find", detail: `${firstLine(pattern, 60)}${path ? ` in ${path}` : ""}` };
		}
		case "multi_grep":
		case "fff-multi-grep": {
			const patterns = Array.isArray(a.patterns) ? a.patterns.map(asString).join(" | ") : asString(a.pattern);
			return { icon: "⌕", label: "Multi-grep", detail: firstLine(patterns, 80) };
		}
		case "ls":
			return { icon: "▦", label: "List", detail: asString(a.path ?? ".") };
		case "codemode": {
			const first = asString(a.code).split("\n").map((line) => line.trim()).find(Boolean) ?? "";
			return { icon: "⚙", label: "Codemode", detail: firstLine(first, 80) };
		}
		case "tool_search":
			return { icon: "⌕", label: "Tool search", detail: firstLine(asString(a.query), 80) };
		case "todo": {
			const todos = Array.isArray(a.todos) ? a.todos : undefined;
			const changes = Array.isArray(a.update) ? a.update.length : 0;
			const removes = Array.isArray(a.remove) ? a.remove.length : 0;
			const adds = Array.isArray(a.add) ? a.add.length : 0;
			const detail = todos ? `${todos.length} items` : [changes ? `${changes} updated` : "", removes ? `${removes} removed` : "", adds ? `${adds} added` : ""].filter(Boolean).join(" · ");
			return { icon: "☑", label: "Todo", detail };
		}
		default: {
			const first = Object.values(a).find((value) => typeof value === "string");
			return { icon: "●", label: toolName, detail: first ? firstLine(first, 80) : "" };
		}
	}
}

export function toolCallSummary(toolName: string, args: Record<string, unknown> | undefined): CallSummary {
	const summary = rawToolCallSummary(toolName, args);
	return { ...summary, detail: sanitizeLine(summary.detail) };
}

function resultText(result: ToolResultLike): string {
	if (!Array.isArray(result?.content)) return "";
	return result.content
		.map((block) => block?.type === "text" ? sanitizeTerminal(block.text ?? "") : block?.type === "image" ? `[image: ${block.mimeType ?? "image"}]` : "")
		.filter(Boolean)
		.join("\n");
}

function lineCount(text: string): number {
	const trimmed = text.replace(/\n+$/, "");
	return trimmed ? trimmed.split("\n").length : 0;
}

function plural(count: number, one: string, many = `${one}s`): string {
	return `${count} ${count === 1 ? one : many}`;
}

function lines(text: string, tone: Tone): PlainLine[] {
	return text.split("\n").map((line) => ({ text: line, tone }));
}

function capped(linesToShow: PlainLine[], limit: number, expanded: boolean): PlainLine[] {
	if (expanded || linesToShow.length <= limit) return linesToShow;
	const shown = linesToShow.slice(0, Math.max(0, limit - 1));
	return [...shown, { text: `… +${linesToShow.length - shown.length} more lines · ctrl+o to expand`, tone: "dim" }];
}

function details(value: unknown): Record<string, unknown> {
	return value && typeof value === "object" && !Array.isArray(value) ? value as Record<string, unknown> : {};
}

function diffStats(diff: string): { added: number; removed: number } {
	let added = 0;
	let removed = 0;
	for (const line of diff.split("\n")) {
		if (line.startsWith("+")) added++;
		else if (line.startsWith("-")) removed++;
	}
	return { added, removed };
}

function diffLines(diff: string): PlainLine[] {
	return sanitizeTerminal(diff).split("\n").map((line) => ({
		text: line,
		tone: line.startsWith("+") ? "diffAdded" : line.startsWith("-") ? "diffRemoved" : "diffContext",
	}));
}

function nestedCalls(detailsValue: Record<string, unknown>, expanded: boolean): PlainLine[] {
	const calls = detailsValue.calls;
	if (!Array.isArray(calls) || calls.length === 0) return [];
	const rows: PlainLine[] = [];
	const shown = expanded ? calls : calls.slice(0, NESTED_PREVIEW);
	for (const raw of shown) {
		if (!raw || typeof raw !== "object") continue;
		const call = raw as Record<string, unknown>;
		const name = sanitizeLine(asString(call.name) || "call");
		const status = asString(call.status) || "ok";
		const args = call.args;
		let detail = "";
		if (args && typeof args === "object" && !Array.isArray(args)) {
			const record = args as Record<string, unknown>;
			detail = firstLine(asString(record.path ?? record.file_path ?? record.command ?? record.query ?? record.pattern ?? record.name ?? ""), 60);
		} else if (typeof args === "string") {
			detail = firstLine(args, 60);
		}
		const duration = typeof call.durationMs === "number" && Number.isFinite(call.durationMs) ? ` · ${Math.round(call.durationMs)}ms` : "";
		const error = status === "error" && typeof call.error === "string" ? ` · ${firstLine(call.error, 60)}` : "";
		const mark = status === "error" ? "✗" : status === "running" ? "◐" : "✓";
		rows.push({ text: `  ↳ ${mark} ${name}${detail ? ` ${detail}` : ""}${duration}${error}`, tone: status === "error" ? "error" : "dim" });
	}
	if (!expanded && calls.length > shown.length) rows.push({ text: `  ↳ … +${calls.length - shown.length} more calls · ctrl+o`, tone: "dim" });
	return rows;
}

function summarizeTextResult(toolName: string, result: ToolResultLike, text: string, ctx: ResultContext): string {
	const info = details(result.details);
	switch (toolName) {
		case "read": {
			const image = Array.isArray(result.content) && result.content.some((block) => block?.type === "image");
			return image ? "image" : plural(lineCount(text), "line");
		}
		case "grep":
		case "ffgrep":
		case "multi_grep":
		case "fff-multi-grep": {
			if (/^No (?:matches|files found)/i.test(text.trim())) return "No matches";
			const matched = typeof info.totalMatched === "number" ? info.totalMatched : undefined;
			const files = new Set<string>();
			let count = 0;
			for (const line of text.split("\n")) {
				const match = /^([^:\n]+):\d+:/.exec(line);
				if (match) { count++; files.add(match[1]!); }
			}
			if (matched !== undefined) return `${plural(matched, "match", "matches")}${files.size ? ` in ${plural(files.size, "file")}` : ""}`;
			return `${plural(count, "match", "matches")}${files.size ? ` in ${plural(files.size, "file")}` : ""}`;
		}
		case "find":
		case "fffind": {
			if (/^No files found/i.test(text.trim())) return "No files";
			const matched = typeof info.totalMatched === "number" ? info.totalMatched : undefined;
			return plural(matched ?? lineCount(text), "file");
		}
		case "ls":
			return text.trim() === "(empty directory)" ? "empty" : plural(lineCount(text), "entry", "entries");
		case "tool_search": {
			const loaded = Array.isArray(info.loaded) ? info.loaded : undefined;
			if (!loaded) return plural(lineCount(text), "line");
			return loaded.length ? `Loaded ${plural(loaded.length, "tool")}` : "No matching tools";
		}
		case "bash":
		case "powershell":
			return `${plural(lineCount(text), "line")}${ctx.durationMs !== undefined ? ` · ${Math.round(ctx.durationMs)}ms` : ""}`;
		default:
			return plural(lineCount(text), "line");
	}
}

export function summarizeResult(
	toolName: string,
	result: ToolResultLike,
	ctx: ResultContext = {},
	expanded = false,
): ResultSummary {
	const args = ctx.args ?? {};
	const info = details(result?.details);
	const rawText = resultText(result);
	const isError = ctx.isError === true;
	const isPartial = ctx.isPartial === true;

	if (isPartial) {
		const tail = rawText.split("\n").slice(-2).filter(Boolean).map((line) => ({ text: line, tone: "dim" as const }));
		return { status: "running", summary: "running", body: tail };
	}

	if (isError) {
		const errorLines = lines(rawText || "failed", "error");
		return { status: "error", summary: "failed", body: capped(errorLines, ERROR_PREVIEW_LINES, expanded) };
	}

	if (toolName === "edit") {
		const diff = typeof info.diff === "string" ? info.diff : "";
		const stats = diffStats(diff);
		const body: PlainLine[] = [];
		const returned = rawText.trim();
		if (returned) body.push(...lines(returned, "output"));
		if (diff) body.push(...capped(diffLines(diff), DIFF_PREVIEW_LINES, expanded));
		return { status: "ok", summary: diff ? `+${stats.added} −${stats.removed}` : "done", body };
	}

	if (toolName === "write") {
		const body: PlainLine[] = [];
		const returned = rawText.trim();
		if (returned) body.push(...lines(returned, "output"));
		const content = typeof args.content === "string" ? args.content : "";
		if (content) {
			const preview = sanitizeTerminal(content).split("\n").map((line) => ({ text: `+${line}`, tone: "diffAdded" as const }));
			body.push(...capped(preview, DIFF_PREVIEW_LINES, expanded));
		}
		const count = content ? sanitizeTerminal(content).replace(/\n$/, "").split("\n").length : 0;
		return { status: "ok", summary: count ? plural(count, "line") : "done", body };
	}

	if (toolName === "codemode") {
		const calls = Array.isArray(info.calls) ? info.calls : [];
		const failed = calls.filter((call) => call && typeof call === "object" && (call as { status?: string }).status === "error").length;
		const counts = new Map<string, number>();
		for (const raw of calls) {
			if (!raw || typeof raw !== "object") continue;
			const name = sanitizeLine(asString((raw as { name?: unknown }).name) || "call");
			counts.set(name, (counts.get(name) ?? 0) + 1);
		}
		const breakdown = [...counts].map(([name, count]) => `${name}×${count}`).join(" ");
		const summary = [
			calls.length ? `${plural(calls.length, "call")}${breakdown ? ` (${breakdown})` : ""}` : "",
			failed ? `${failed} failed` : "",
			ctx.durationMs !== undefined ? `${Math.round(ctx.durationMs)}ms` : "",
		].filter(Boolean).join(" · ") || "done";
		const body: PlainLine[] = [...nestedCalls(info, expanded)];
		if (expanded && rawText) body.push(...lines(rawText, "output"));
		return { status: "ok", summary, body };
	}

	if (toolName === "todo") {
		const todos = Array.isArray(info.todos) ? info.todos : Array.isArray(args.todos) ? args.todos : [];
		const list = Array.isArray(todos) ? todos : [];
		const done = list.filter((item) => item && typeof item === "object" && (item as { status?: string }).status === "completed").length;
		const body: PlainLine[] = [];
		const returned = rawText.trim();
		if (returned && expanded) body.push(...lines(returned, "output"));
		if (expanded) {
			for (const item of list) {
				const t = item as { content?: unknown; status?: unknown; result?: unknown };
				const mark = t.status === "completed" ? "✓" : t.status === "in_progress" ? "◐" : "○";
				body.push({ text: `${mark} ${sanitizeLine(asString(t.content))}${t.result ? ` → ${sanitizeLine(asString(t.result))}` : ""}`, tone: "output" });
			}
		}
		return { status: "ok", summary: list.length ? `${done}/${list.length} done` : "done", body };
	}

	const returned = rawText.trim();
	if (expanded) {
		return { status: "ok", summary: summarizeTextResult(toolName, result, rawText, ctx), body: returned ? lines(rawText, "output") : [] };
	}
	return { status: "ok", summary: summarizeTextResult(toolName, result, rawText, ctx), body: [] };
}
