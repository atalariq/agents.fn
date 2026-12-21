// Credential redaction for model-visible text and tool output.
// Conservative, high-confidence patterns only; values are replaced with [redacted].

export interface RedactResult {
	text: string;
	count: number;
}

const RULES: Array<{ pattern: RegExp; replace: (match: string, ...groups: string[]) => string }> = [
	{
		pattern: /-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----/g,
		replace: () => "[redacted private key]",
	},
	{
		pattern: /\bsk-[A-Za-z0-9_-]{16,}\b/g,
		replace: () => "[redacted]",
	},
	{
		pattern: /\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b/g,
		replace: () => "[redacted]",
	},
	{
		pattern: /\bxox[baprs]-[A-Za-z0-9-]{10,}\b/g,
		replace: () => "[redacted]",
	},
	{
		pattern: /\b(?:AKIA|ASIA)[0-9A-Z]{16}\b/g,
		replace: () => "[redacted]",
	},
	{
		pattern: /\bAIza[0-9A-Za-z_-]{35}\b/g,
		replace: () => "[redacted]",
	},
	{
		pattern: /\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b/g,
		replace: () => "[redacted]",
	},
	{
		pattern: /(https?:\/\/[^\/\s:@]+:)([^\/\s@]+)(@)/g,
		replace: (_match, prefix, _password, suffix) => `${prefix}[redacted]${suffix}`,
	},
	{
		pattern: /(\b(?:api[_-]?key|apikey|access[_-]?token|refresh[_-]?token|auth[_-]?token|client[_-]?secret|private[_-]?key|password|passwd|secret)\b["']?\s*[:=]\s*["']?)([A-Za-z0-9_\-./+=]{12,})(["']?)/gi,
		replace: (_match, prefix, _value, suffix) => `${prefix}[redacted]${suffix}`,
	},
];

export function redactSecrets(input: string): RedactResult {
	let text = String(input ?? "");
	let count = 0;
	for (const rule of RULES) {
		text = text.replace(rule.pattern, (...args: unknown[]) => {
			const match = String(args[0] ?? "");
			if (match.includes("[redacted]")) return match;
			count += 1;
			return rule.replace(match, ...args.slice(1).map((value) => String(value ?? "")));
		});
	}
	return { text, count };
}

export function redactDeep(value: unknown): { value: unknown; count: number } {
	if (typeof value === "string") {
		const result = redactSecrets(value);
		return { value: result.text, count: result.count };
	}
	if (Array.isArray(value)) {
		let count = 0;
		const next = value.map((item) => {
			const result = redactDeep(item);
			count += result.count;
			return result.value;
		});
		return { value: next, count };
	}
	if (value && typeof value === "object") {
		let count = 0;
		const record = value as Record<string, unknown>;
		const next: Record<string, unknown> = {};
		for (const [key, item] of Object.entries(record)) {
			const result = redactDeep(item);
			count += result.count;
			next[key] = result.value;
		}
		return { value: next, count };
	}
	return { value, count: 0 };
}

export interface RedactedMessages {
	messages: unknown[];
	count: number;
}

function redactBlock(block: unknown): { value: unknown; count: number } {
	if (!block || typeof block !== "object" || Array.isArray(block)) return { value: block, count: 0 };
	const record = block as Record<string, unknown>;
	const type = typeof record.type === "string" ? record.type : "";
	// Thinking blocks carry provider signatures; changing their bytes breaks replay.
	if (type === "thinking" || type === "redacted_thinking") return { value: block, count: 0 };
	const next: Record<string, unknown> = { ...record };
	let count = 0;
	for (const key of ["text", "thinking"]) {
		if (typeof next[key] === "string" && type !== "thinking") {
			const result = redactSecrets(next[key] as string);
			next[key] = result.text;
			count += result.count;
		}
	}
	if (next.arguments !== undefined) {
		if (typeof next.arguments === "string") {
			const result = redactSecrets(next.arguments);
			next.arguments = result.text;
			count += result.count;
		} else {
			const result = redactDeep(next.arguments);
			next.arguments = result.value;
			count += result.count;
		}
	}
	if (next.input !== undefined) {
		if (typeof next.input === "string") {
			const result = redactSecrets(next.input);
			next.input = result.text;
			count += result.count;
		} else {
			const result = redactDeep(next.input);
			next.input = result.value;
			count += result.count;
		}
	}
	if (Array.isArray(next.content)) next.content = next.content.map((item) => {
		const result = redactBlock(item);
		count += result.count;
		return result.value;
	});
	return { value: next, count };
}

/** Schema-aware scrubber for conversation messages before any model request. */
export function redactMessages(messages: unknown[]): RedactedMessages {
	let count = 0;
	const next = messages.map((message) => {
		if (!message || typeof message !== "object") return message;
		const record = message as Record<string, unknown>;
		const out: Record<string, unknown> = { ...record };
		if (typeof out.content === "string") {
			const result = redactSecrets(out.content);
			out.content = result.text;
			count += result.count;
		} else if (Array.isArray(out.content)) {
			out.content = out.content.map((block) => {
				const result = redactBlock(block);
				count += result.count;
				return result.value;
			});
		}
		return out;
	});
	return { messages: next, count };
}

export function redactContentBlock(block: unknown): { value: unknown; count: number } {
	return redactBlock(block);
}
