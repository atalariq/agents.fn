const token = /(?:[A-Za-z0-9_./,:=@%+~-]+|'[^'\r\n]*'|"[A-Za-z0-9_./,:=@%+~ -]*")(?: +|(?=\||$))/y;
const flags: Record<string, ReadonlySet<string>> = {
	ls: new Set(["-a", "-A", "-l", "-al", "-la", "-h", "-d", "--"]),
	rg: new Set(["-n", "-i", "-F", "-l", "-c", "--files", "--no-config", "--"]),
	grep: new Set(["-n", "-i", "-F", "-l", "-c", "--"]),
	wc: new Set(["-l", "-c", "-w", "--"]),
	pwd: new Set(["-P", "-L"]),
};

function gitInspection(args: string[]): boolean {
	if (args.shift() !== "--no-optional-locks" || args.shift() !== "--no-pager") return false;
	const subcommand = args.shift();
	switch (subcommand) {
		case "status":
			return args.every((arg) => ["--short", "--branch", "-sb", "--untracked-files=no"].includes(arg));
		case "log":
			return args.every((arg) => ["--oneline", "--no-decorate"].includes(arg) || /^-[1-9][0-9]?$/.test(arg));
		case "diff":
			return args.includes("--no-ext-diff") && args.includes("--no-textconv") &&
				args.every((arg) => ["--no-ext-diff", "--no-textconv", "--stat", "--name-only", "--cached", "--check"].includes(arg));
		default:
			return false;
	}
}

export function planShell(command: unknown, hasRipgrepConfig = false): { git: boolean; worktree: boolean } | undefined {
	if (typeof command !== "string" || /[^\x20-\x7e]/.test(command)) return;
	const input = command.trim();
	const words: string[] = [];
	let git = false;
	let worktree = false;
	for (let i = 0; i <= input.length;) {
		if (i === input.length || input[i] === "|") {
			const name = words.shift();
			if (name === "git") {
				const subcommand = words[2];
				const cached = words.includes("--cached");
				if (!gitInspection(words)) return;
				git = true;
				worktree ||= subcommand === "status" || (subcommand === "diff" && !cached);
			} else {
				if (!name || !Object.hasOwn(flags, name) || words.some((arg) => arg.startsWith("-") && !flags[name]!.has(arg))) return;
				if (name === "rg" && hasRipgrepConfig && words[0] !== "--no-config") return;
			}
			words.length = 0;
			if (i === input.length) return { git, worktree };
			i++;
			while (input[i] === " ") i++;
			continue;
		}
		token.lastIndex = i;
		const match = token.exec(input);
		if (!match) return;
		let arg = match[0].trimEnd();
		if (arg.startsWith("'") || arg.startsWith('"')) arg = arg.slice(1, -1);
		// An unquoted leading tilde changes the argument before execution.
		if (match[0].startsWith("~")) return;
		words.push(arg);
		i = token.lastIndex;
	}
}
