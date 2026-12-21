// Loose destructive-command advice. This never blocks; it only labels commands
// worth a second look before the user relies on the result.

export interface DestructiveAdvice {
	title: string;
	advice: string;
}

function splitCommands(command: string): string[] {
	return command.split(/&&|\|\||;|\n/).map((part) => part.trim()).filter(Boolean);
}

function rmIsDangerous(part: string): boolean {
	const match = /\brm\s+([^|&;]+)/.exec(part);
	if (!match) return false;
	const words = match[1]!.trim().split(/\s+/).filter(Boolean);
	const flags = words.filter((word) => word.startsWith("-"));
	const recursive = flags.some((flag) => flag === "--recursive" || /^-[A-Za-z]*[rR][A-Za-z]*$/.test(flag));
	const force = flags.some((flag) => flag === "--force" || /^-[A-Za-z]*f[A-Za-z]*$/.test(flag));
	if (!recursive || !force) return false;
	const targets = words.filter((word) => !word.startsWith("-"));
	return targets.some((target) => {
		const value = target.replace(/^["']|["']$/g, "");
		if (value === "/" || value === "~" || value === "$HOME" || value === "${HOME}" || value === "." || value === "..") return true;
		if (value === "*" || value.endsWith("/*") || value.startsWith("~/")) return true;
		if (value.startsWith("/") && !value.startsWith("/tmp/") && value !== "/tmp") return true;
		return false;
	});
}

export function classifyDestructive(command: string): DestructiveAdvice | undefined {
	const text = String(command ?? "");
	for (const part of splitCommands(text)) {
		if (rmIsDangerous(part)) {
			return { title: "recursive delete", advice: "This removes a broad or absolute path. The command was not blocked; check the target before relying on it." };
		}
		if (/\bgit\s+reset\s+--hard\b/.test(part)) {
			return { title: "git reset --hard", advice: "This discards uncommitted changes. The command was not blocked; confirm that is intended." };
		}

		if (/\bgit\s+clean\b/.test(part)) {
			const args = part.split(/\s+/).slice(2);
			const dryRun = args.some((arg) => arg === "--dry-run" || /^-[A-Za-z]*n[A-Za-z]*$/.test(arg));
			const force = args.some((arg) => arg === "--force" || /^-[A-Za-z]*f[A-Za-z]*$/.test(arg));
			if (force && !dryRun) return { title: "git clean", advice: "This deletes untracked files. The command was not blocked; confirm the path and preview first." };
		}
		if (/\bgit\s+push\b/.test(part) && /(?:^|\s)(?:--force|-f)(?:\s|$)/.test(part)) {
			return { title: "force push", advice: "Force-pushing rewrites remote history. The command was not blocked; use --force-with-lease or confirm the branch." };
		}
		if (/\bgit\s+checkout\s+--\s+\./.test(part) || /\bgit\s+restore\s+\./.test(part)) {
			return { title: "working tree overwrite", advice: "This overwrites working-tree changes. The command was not blocked; verify there is nothing you need to keep." };
		}
		if (/\b(?:DROP\s+(?:TABLE|DATABASE)|TRUNCATE\s+TABLE)\b/i.test(part)) {
			return { title: "destructive SQL", advice: "This drops or truncates data. The command was not blocked; verify the connection and target first." };
		}
		if (/\b(?:mkfs(?:\.\w+)?|dd\b[^\n]*\bof=\/dev\/|chmod\s+-R\s+777\s+\/(?:\s|$)|chown\s+-R\s+[^\n]*\s+\/(?:\s|$))/.test(part)) {
			return { title: "system-level change", advice: "This changes a device, root permissions, or system-wide ownership. The command was not blocked; double-check the target." };
		}
	}
	return undefined;
}
