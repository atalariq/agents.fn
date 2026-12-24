// @ts-nocheck -- Pi host packages are injected at runtime, not present in the repo tree.
// Lightweight local workhorse guard inspired by the core runtime mechanisms of
// PathGuided/modulator (Apache-2.0):
//   1. block-root-traversal: refuse broad find/ls/grep lookups targeting /, $HOME, or outside cwd.
//   2. edit-mismatch recovery: append a bounded current file excerpt when an edit fails to match.
//   3. offload-large-output: store >16 KiB tool outputs outside the repo and return a compact
//      error-preserving summary with the offload path.
// Adds zero tokens on healthy turns.

import { randomBytes } from "node:crypto";
import { mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { isAbsolute, join, relative, resolve } from "node:path";
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

export const DEFAULT_OFFLOAD_BYTES = 16 * 1024;
const MAX_EDIT_READ_BYTES = 512 * 1024;
const EXCERPT_WINDOW_LINES = 30;
const EXCERPT_MAX_CHARS = 2500;
const TRAVERSAL_TOOLS = new Set(["find", "ls", "grep", "multi_grep"]);

export interface TraversalCheck {
	blocked: boolean;
	reason?: string;
	target?: string;
}

export function checkBroadTraversal(
	toolName: string,
	input: Record<string, unknown> | undefined,
	cwd: string,
	homeDir: string = homedir(),
): TraversalCheck {
	if (!TRAVERSAL_TOOLS.has(toolName) || !input) return { blocked: false };
	const raw =
		(typeof input.path === "string" && input.path.trim()) ||
		(typeof input.dir === "string" && input.dir.trim()) ||
		(typeof input.directory === "string" && input.directory.trim()) ||
		"";
	if (!raw) return { blocked: false };

	const expanded = raw === "~" ? homeDir : raw.startsWith("~/") ? join(homeDir, raw.slice(2)) : raw;
	const resolvedCwd = resolve(cwd);
	const resolvedHome = resolve(homeDir);
	const target = isAbsolute(expanded) ? resolve(expanded) : resolve(resolvedCwd, expanded);

	if (target === "/" || target === resolvedHome) {
		return {
			blocked: true,
			target,
			reason: `Refused broad ${toolName} targeting ${target}. Scope lookups to a directory inside the repository.`,
		};
	}

	// Allow /tmp for scratch/test lookups; block parent traversals outside cwd.
	if (target === "/tmp" || target.startsWith("/tmp/")) {
		return { blocked: false };
	}

	const rel = relative(resolvedCwd, target);
	if (rel.startsWith("..") || isAbsolute(rel)) {
		return {
			blocked: true,
			target,
			reason: `Refused broad ${toolName} targeting ${target} (outside workspace ${resolvedCwd}). Scope lookups inside the repository.`,
		};
	}

	return { blocked: false };
}

export function isEditMismatchError(text: string): boolean {
	return /(?:not found|did not match|could not find|no match|exact text|oldText|old_string|target text)/i.test(text);
}

export function buildEditMismatchExcerpt(
	filePath: string,
	oldText: string | undefined,
	cwd: string,
): string | null {
	if (!filePath) return null;
	const target = isAbsolute(filePath) ? filePath : resolve(cwd, filePath);
	let size = 0;
	try {
		const st = statSync(target);
		if (!st.isFile()) return null;
		size = st.size;
	} catch {
		return null;
	}
	if (size === 0 || size > MAX_EDIT_READ_BYTES) return null;

	let content = "";
	try {
		content = readFileSync(target, "utf8");
	} catch {
		return null;
	}

	const lines = content.split(/\r?\n/);
	let anchor = 0;

	if (oldText && oldText.trim()) {
		const needles = oldText
			.split(/\r?\n/)
			.map((line) => line.trim())
			.filter((line) => line.length >= 6)
			.sort((a, b) => b.length - a.length);

		for (const needle of needles.slice(0, 5)) {
			const idx = lines.findIndex((line) => line.includes(needle));
			if (idx !== -1) {
				anchor = idx;
				break;
			}
		}
	}

	const half = Math.floor(EXCERPT_WINDOW_LINES / 2);
	const start = Math.max(0, anchor - half);
	const end = Math.min(lines.length, start + EXCERPT_WINDOW_LINES);
	const formatted = lines
		.slice(start, end)
		.map((line, i) => `${start + i + 1}: ${line}`)
		.join("\n");

	const clipped =
		formatted.length > EXCERPT_MAX_CHARS
			? `${formatted.slice(0, EXCERPT_MAX_CHARS)}\n…(truncated)`
			: formatted;

	return `[workhorse-guard edit-mismatch] Current excerpt of ${filePath} (lines ${start + 1}-${end} of ${lines.length}):\n${clipped}`;
}

export interface OffloadOptions {
	maxBytes?: number;
	stateDir?: string;
	cwd?: string;
}

export interface OffloadResult {
	offloaded: boolean;
	text: string;
	path?: string;
	bytes: number;
}

export function defaultOffloadDir(env: NodeJS.ProcessEnv = process.env): string {
	const xdgState = env.XDG_STATE_HOME?.trim();
	const base = xdgState ? resolve(xdgState) : join(homedir(), ".local", "state");
	return join(base, "pi", "offload");
}

export function offloadLargeOutput(
	toolName: string,
	text: string,
	options: OffloadOptions = {},
): OffloadResult {
	const bytes = Buffer.byteLength(text, "utf8");
	const maxBytes = options.maxBytes ?? DEFAULT_OFFLOAD_BYTES;
	if (bytes <= maxBytes) {
		return { offloaded: false, text, bytes };
	}

	const dir = options.stateDir ? resolve(options.stateDir) : defaultOffloadDir();
	if (options.cwd) {
		const rel = relative(resolve(options.cwd), dir);
		if (!rel.startsWith("..") && !isAbsolute(rel)) {
			// Never write offload logs inside the repository checkout.
			return { offloaded: false, text, bytes };
		}
	}

	mkdirSync(dir, { recursive: true, mode: 0o700 });
	const safeTool = toolName.replace(/[^a-zA-Z0-9_-]/g, "_") || "tool";
	const stamp = new Date().toISOString().replace(/[:.]/g, "-");
	const suffix = randomBytes(4).toString("hex");
	const outPath = join(dir, `${stamp}-${safeTool}-${suffix}.log`);
	writeFileSync(outPath, text, { encoding: "utf8", mode: 0o600 });

	const lines = text.split(/\r?\n/);
	const head = text.slice(0, 2000).trimEnd();
	const tail = text.slice(-2000).trimStart();
	const errorLines: string[] = [];
	const seen = new Set<string>();
	for (const line of lines) {
		if (/(?:^|\b)(?:error|fail(?:ed|ure)?|exception|panic|fatal|assert|traceback)\b/i.test(line)) {
			const trimmed = line.trim();
			if (trimmed && !seen.has(trimmed)) {
				seen.add(trimmed);
				errorLines.push(trimmed.slice(0, 240));
				if (errorLines.length >= 15) break;
			}
		}
	}

	const sections = [
		`[workhorse-guard offload] ${toolName} output (${bytes} bytes, ${lines.length} lines) saved to ${outPath}`,
		"--- head ---",
		head,
	];
	if (errorLines.length > 0) {
		sections.push("--- matched error/failure lines ---", errorLines.join("\n"));
	}
	sections.push("--- tail ---", tail, `Read full output if needed: ${outPath}`);

	return {
		offloaded: true,
		text: sections.join("\n"),
		path: outPath,
		bytes,
	};
}

function extractText(content: unknown): string {
	if (!Array.isArray(content)) return typeof content === "string" ? content : "";
	return content
		.filter((block) => block && typeof block === "object" && (block as { type?: string }).type === "text")
		.map((block) => String((block as { text?: unknown }).text ?? ""))
		.join("\n");
}

export default function workhorseGuard(pi: ExtensionAPI) {
	const editCalls = new Map<string, { path: string; oldText?: string }>();

	pi.on("tool_call", async (event, ctx) => {
		const cwd = ctx?.cwd || process.cwd();
		const input = (event.input ?? {}) as Record<string, unknown>;

		const traversal = checkBroadTraversal(event.toolName, input, cwd);
		if (traversal.blocked) {
			return { block: true, reason: traversal.reason };
		}

		if (event.toolName === "edit") {
			const filePath =
				(typeof input.path === "string" && input.path) ||
				(typeof input.file_path === "string" && input.file_path) ||
				"";
			const oldText =
				(typeof input.oldText === "string" && input.oldText) ||
				(typeof input.old_string === "string" && input.old_string) ||
				undefined;
			if (filePath && event.toolCallId) {
				editCalls.set(event.toolCallId, { path: filePath, oldText });
			}
		}
	});

	pi.on("tool_result", async (event, ctx) => {
		const cwd = ctx?.cwd || process.cwd();
		let content = Array.isArray(event.content) ? [...event.content] : event.content;
		let changed = false;

		if (event.toolName === "edit") {
			const call = event.toolCallId ? editCalls.get(event.toolCallId) : undefined;
			if (event.toolCallId) editCalls.delete(event.toolCallId);
			const resultText = extractText(content);
			if (event.isError && call && isEditMismatchError(resultText)) {
				const excerpt = buildEditMismatchExcerpt(call.path, call.oldText, cwd);
				if (excerpt) {
					content = Array.isArray(content)
						? [...content, { type: "text", text: excerpt }]
						: [{ type: "text", text: excerpt }];
					changed = true;
				}
			}
		}

		if (Array.isArray(content)) {
			const next = content.map((block) => {
				if (block && typeof block === "object" && (block as { type?: string }).type === "text") {
					const raw = String((block as { text?: unknown }).text ?? "");
					const res = offloadLargeOutput(event.toolName, raw, { cwd });
					if (res.offloaded) {
						changed = true;
						return { ...block, text: res.text };
					}
				}
				return block;
			});
			content = next;
		}

		if (!changed) return;
		return { content };
	});

	pi.on("tool_execution_end", async (event) => {
		if (event.toolCallId) editCalls.delete(event.toolCallId);
	});
}
