// Non-LLM emergency handover for Pi: writes a portable `.local/handoff/<slug>.md`
// automatically when a provider hits a usage or rate limit, or on demand via
// `/handover [slug] [--to <target>] [--no-xmsg]`. When `xmsg` is available and a
// live non-Pi harness is registered, it pings that peer automatically.

import { execFileSync, spawn } from "node:child_process";
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import { join, relative } from "node:path";
import type { ExtensionAPI, ExtensionContext } from "@earendil-works/pi-coding-agent";
import { redactSecrets } from "./lib/redact.ts";

export interface TodoItem {
  content: string;
  status: string;
  result?: string;
}

export interface GitSnapshot {
  repoRoot: string;
  repository: string;
  branch: string;
  revision: string;
  statusShort: string;
  diffStat: string;
}

export interface HandoffSnapshot {
  slug: string;
  trigger: "usage-limit" | "manual";
  errorMessage?: string;
  sessionId: string;
  modelLabel: string;
  git: GitSnapshot;
  goal?: string;
  tasks: TodoItem[];
  recentPrompts: string[];
  recentTools: string[];
  timestampIso: string;
}

export interface XmsgRecipient {
  address: string;
  kind?: string;
  harness?: string;
  label?: string;
  status?: string;
  registered_at?: number;
}

export interface XmsgNotifyResult {
  sent: boolean;
  recipient?: string;
  harness?: string;
  reason?: string;
}

export interface RunnerDeps {
  exec?: (file: string, args: string[], cwd: string, timeoutMs?: number) => string;
}

const DEFAULT_PEER_PREFERENCE = ["agy", "claude", "opencode", "codex"] as const;

const USAGE_LIMIT_PATTERNS: readonly RegExp[] = [
  /\b429\b/,
  /\brate[ _-]?limit(?:ed|s|_exceeded)?\b/i,
  /\btoo many requests\b/i,
  /\busage[ _-]?limit(?:s|_exceeded|_reached)?\b/i,
  /\bquota(?:[ _-]?exceeded)?\b/i,
  /\binsufficient_quota\b/i,
  /\bcredit balance\b/i,
  /\b(?:weekly|daily|monthly|spending|plan)[ _-]?limit\b/i,
  /\b(?:hit|reached|exceeded) (?:your |the )?(?:usage |rate |plan )?limit\b/i,
  /\blimit reached\b/i,
  /\bbilling[ _-]?(?:hard[ _-]?limit|limit)\b/i,
];

export function isUsageLimitError(message: unknown): boolean {
  if (typeof message !== "string") return false;
  const trimmed = message.trim();
  if (!trimmed) return false;
  return USAGE_LIMIT_PATTERNS.some((pattern) => pattern.test(trimmed));
}

export function sanitizeSlug(raw: string | undefined, fallback = "auto-limit"): string {
  const cleaned = (raw ?? "")
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9._-]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 64);
  return cleaned || fallback;
}

function defaultExec(file: string, args: string[], cwd: string, timeoutMs = 3000): string {
  return execFileSync(file, args, {
    cwd,
    encoding: "utf8",
    timeout: timeoutMs,
    maxBuffer: 256 * 1024,
    stdio: ["ignore", "pipe", "pipe"],
  }).trim();
}

function safeExec(
  exec: NonNullable<RunnerDeps["exec"]>,
  file: string,
  args: string[],
  cwd: string,
  timeoutMs = 3000,
): string | undefined {
  try {
    return exec(file, args, cwd, timeoutMs);
  } catch {
    return undefined;
  }
}

export function collectGitSnapshot(cwd: string, deps: RunnerDeps = {}): GitSnapshot {
  const exec = deps.exec ?? defaultExec;
  const repoRoot = safeExec(exec, "git", ["rev-parse", "--show-toplevel"], cwd) || cwd;
  const repository = safeExec(exec, "git", ["remote", "get-url", "origin"], repoRoot) || "(local checkout)";
  const branch = safeExec(exec, "git", ["branch", "--show-current"], repoRoot) || "(detached HEAD)";
  const revision = safeExec(exec, "git", ["rev-parse", "HEAD"], repoRoot) || "unknown";
  const statusShort = safeExec(exec, "git", ["status", "--short"], repoRoot) ?? "";
  const diffStat = safeExec(exec, "git", ["diff", "--stat"], repoRoot) ?? "";
  return { repoRoot, repository, branch, revision, statusShort, diffStat };
}

function textFromContent(content: unknown): string {
  if (typeof content === "string") return content;
  if (!Array.isArray(content)) return "";
  return content
    .filter(
      (block): block is { type: string; text?: string } =>
        Boolean(block) && typeof block === "object" && (block as { type?: unknown }).type === "text",
    )
    .map((block) => block.text ?? "")
    .join(" ");
}

function compactLine(text: string, maxChars = 220): string {
  const single = redactSecrets(text).text.replace(/\s+/g, " ").trim();
  if (single.length <= maxChars) return single;
  return `${single.slice(0, Math.max(0, maxChars - 1))}…`;
}

export function extractGoalFromBranch(branch: readonly unknown[]): string | undefined {
  let latest: unknown;
  for (const entry of branch) {
    const item = entry as { type?: string; customType?: string; data?: unknown };
    if (item?.type === "custom" && item.customType === "goal") {
      latest = item.data;
    }
  }
  if (!latest) return undefined;
  if (typeof latest === "string") return compactLine(latest, 400);
  if (typeof latest === "object" && "goal" in latest && typeof (latest as { goal?: unknown }).goal === "string") {
    return compactLine((latest as { goal: string }).goal, 400);
  }
  return compactLine(JSON.stringify(latest), 400);
}

export function extractTasksFromBranch(branch: readonly unknown[]): TodoItem[] {
  let latest: TodoItem[] = [];
  for (const entry of branch) {
    const item = entry as {
      type?: string;
      customType?: string;
      data?: unknown;
      message?: { role?: string; toolName?: string; details?: { todos?: unknown } };
    };
    if (item?.type === "custom" && item.customType === "tasklist") {
      const data = item.data as { cleared?: boolean; todos?: unknown } | undefined;
      if (data?.cleared) latest = [];
      else if (Array.isArray(data?.todos)) latest = normalizeTodos(data.todos);
    }
    if (item?.type === "message" && item.message?.role === "toolResult" && item.message.toolName === "todo") {
      if (Array.isArray(item.message.details?.todos)) {
        latest = normalizeTodos(item.message.details.todos);
      }
    }
  }
  return latest;
}

function normalizeTodos(raw: unknown[]): TodoItem[] {
  const result: TodoItem[] = [];
  for (const item of raw) {
    if (!item || typeof item !== "object") continue;
    const record = item as { content?: unknown; status?: unknown; result?: unknown };
    if (typeof record.content !== "string" || !record.content.trim()) continue;
    result.push({
      content: compactLine(record.content, 200),
      status: typeof record.status === "string" ? record.status : "pending",
      ...(typeof record.result === "string" && record.result.trim()
        ? { result: compactLine(record.result, 160) }
        : {}),
    });
  }
  return result;
}

export function extractRecentActivity(
  branch: readonly unknown[],
  maxPrompts = 4,
  maxTools = 8,
): { recentPrompts: string[]; recentTools: string[] } {
  const prompts: string[] = [];
  const tools: string[] = [];

  for (const entry of branch) {
    const item = entry as {
      type?: string;
      message?: {
        role?: string;
        content?: unknown;
        toolName?: string;
        isError?: boolean;
      };
    };
    if (item?.type !== "message" || !item.message) continue;
    if (item.message.role === "user") {
      const line = compactLine(textFromContent(item.message.content), 240);
      if (line) prompts.push(line);
    } else if (item.message.role === "toolResult" && typeof item.message.toolName === "string") {
      const status = item.message.isError ? "error" : "ok";
      tools.push(`${item.message.toolName} (${status})`);
    }
  }

  return {
    recentPrompts: prompts.slice(-maxPrompts),
    recentTools: tools.slice(-maxTools),
  };
}

export function buildHandoffMarkdown(snapshot: HandoffSnapshot): string {
  const lines: string[] = [
    `# Handoff: ${snapshot.trigger === "usage-limit" ? "Auto-checkpoint after usage/rate limit" : snapshot.slug}`,
    "",
    `- Repository: \`${snapshot.git.repository}\``,
    `- Worktree: \`.\``,
    `- Branch: \`${snapshot.git.branch}\``,
    `- Revision: \`${snapshot.git.revision}\``,
    `- Session: Pi (\`${snapshot.sessionId}\`, model \`${snapshot.modelLabel}\`)`,
    `- Trigger: \`${snapshot.trigger}\` at \`${snapshot.timestampIso}\``,
    ...(snapshot.errorMessage ? [`- Provider error: \`${compactLine(snapshot.errorMessage, 300)}\``] : []),
    "",
    "## Active state",
    "",
    snapshot.goal ? `- Goal: ${snapshot.goal}` : "- Goal: none recorded",
  ];

  if (snapshot.tasks.length > 0) {
    lines.push("", "### Tasks", "");
    for (const task of snapshot.tasks) {
      const mark = task.status === "completed" ? "x" : task.status === "in_progress" ? "~" : " ";
      const suffix = task.result ? ` — ${task.result}` : "";
      lines.push(`- [${mark}] ${task.content}${suffix}`);
    }
  } else {
    lines.push("- Tasks: none recorded");
  }

  if (snapshot.recentPrompts.length > 0) {
    lines.push("", "### Recent user prompts", "");
    for (const prompt of snapshot.recentPrompts) {
      lines.push(`- ${prompt}`);
    }
  }

  if (snapshot.recentTools.length > 0) {
    lines.push("", "### Recent tool calls", "");
    lines.push(`- ${snapshot.recentTools.join(" -> ")}`);
  }

  lines.push("", "## Working tree", "");
  if (snapshot.git.statusShort) {
    lines.push("```text", snapshot.git.statusShort, "```");
  } else {
    lines.push("Clean working tree.");
  }

  if (snapshot.git.diffStat) {
    lines.push("", "```text", snapshot.git.diffStat, "```");
  }

  lines.push(
    "",
    "## Next action",
    "",
    "Resume this task using `handoff-read`: reconcile the repository, branch, revision, and dirty working tree against this snapshot before editing. Continue the in-progress task or latest user prompt above.",
    "",
    "## Maintainer-only boundary",
    "",
    "This handoff was generated deterministically without an LLM. Treat it as a record, not permission to push, deploy, delete files, or touch secrets.",
    "",
  );

  return lines.join("\n");
}

export function pickLivePeer(
  recipients: readonly XmsgRecipient[],
  preferredHarnesses: readonly string[] = DEFAULT_PEER_PREFERENCE,
): XmsgRecipient | undefined {
  const candidates = recipients.filter(
    (entry) =>
      entry &&
      typeof entry.address === "string" &&
      entry.status === "live" &&
      entry.kind === "instance" &&
      entry.harness !== "pi",
  );
  if (candidates.length === 0) return undefined;

  for (const harness of preferredHarnesses) {
    const match = candidates.find((entry) => entry.harness === harness);
    if (match) return match;
  }
  return candidates[0];
}

export function notifyLivePeer(
  handoffRelPath: string,
  snapshot: HandoffSnapshot,
  options: { target?: string; enabled?: boolean } = {},
  deps: RunnerDeps = {},
): XmsgNotifyResult {
  if (options.enabled === false) {
    return { sent: false, reason: "xmsg disabled by flag" };
  }
  const exec = deps.exec ?? defaultExec;

  let recipient = options.target?.trim();
  let harness: string | undefined;

  if (!recipient) {
    const rawList = safeExec(exec, "xmsg", ["list", "--kind", "instance", "--status", "live", "--json"], snapshot.git.repoRoot, 2000);
    if (!rawList) {
      return { sent: false, reason: "xmsg unavailable" };
    }
    try {
      const parsed = JSON.parse(rawList) as { recipients?: XmsgRecipient[] };
      const picked = pickLivePeer(Array.isArray(parsed.recipients) ? parsed.recipients : []);
      if (!picked) {
        return { sent: false, reason: "no live non-Pi peer on xmsg" };
      }
      recipient = picked.address;
      harness = picked.harness;
    } catch {
      return { sent: false, reason: "invalid xmsg list output" };
    }
  }

  const text = [
    `[limit-handoff] Pi wrote ${handoffRelPath} (${snapshot.trigger}).`,
    `Branch: ${snapshot.git.branch} @ ${snapshot.git.revision.slice(0, 12)}.`,
    `Read ${handoffRelPath} with handoff-read to reconcile and continue.`,
  ].join(" ");

  const idempotencyKey = `limit-handoff-${snapshot.slug}-${snapshot.timestampIso}`;
  const sent = safeExec(
    exec,
    "xmsg",
    ["send", recipient, text, "--from", "pi-limit-handoff", "--idempotency-key", idempotencyKey],
    snapshot.git.repoRoot,
    2500,
  );
  if (sent === undefined) {
    return { sent: false, recipient, harness, reason: "xmsg send failed" };
  }
  return { sent: true, recipient, harness };
}

export function writeLimitHandoff(
  ctx: ExtensionContext,
  options: {
    slug?: string;
    trigger: "usage-limit" | "manual";
    errorMessage?: string;
    target?: string;
    notifyXmsg?: boolean;
  },
  deps: RunnerDeps = {},
): { absolutePath: string; relativePath: string; snapshot: HandoffSnapshot; xmsg: XmsgNotifyResult } {
  const cwd = ctx.cwd || process.cwd();
  const git = collectGitSnapshot(cwd, deps);
  const branch = (() => {
    try {
      const items = ctx.sessionManager?.getBranch?.();
      return Array.isArray(items) ? items : [];
    } catch {
      return [];
    }
  })();

  const sessionId = (() => {
    try {
      return ctx.sessionManager?.getSessionId?.() || "unknown";
    } catch {
      return "unknown";
    }
  })();

  const modelLabel = ctx.model ? `${ctx.model.provider}/${ctx.model.id}` : "unknown";
  const slug = sanitizeSlug(options.slug, options.trigger === "usage-limit" ? "auto-limit" : "manual");
  const { recentPrompts, recentTools } = extractRecentActivity(branch);

  const snapshot: HandoffSnapshot = {
    slug,
    trigger: options.trigger,
    errorMessage: options.errorMessage,
    sessionId,
    modelLabel,
    git,
    goal: extractGoalFromBranch(branch),
    tasks: extractTasksFromBranch(branch),
    recentPrompts,
    recentTools,
    timestampIso: new Date().toISOString(),
  };

  const handoffDir = join(git.repoRoot, ".local", "handoff");
  mkdirSync(handoffDir, { recursive: true });
  const absolutePath = join(handoffDir, `${slug}.md`);
  const relativePath = relative(git.repoRoot, absolutePath) || `.local/handoff/${slug}.md`;

  writeFileSync(absolutePath, buildHandoffMarkdown(snapshot), "utf8");
  const xmsg = notifyLivePeer(relativePath, snapshot, { target: options.target, enabled: options.notifyXmsg }, deps);

  return { absolutePath, relativePath, snapshot, xmsg };
}

export function parseHandoverArgs(raw: string): { slug?: string; target?: string; notifyXmsg: boolean } {
  const tokens = raw.trim().split(/\s+/).filter(Boolean);
  let slug: string | undefined;
  let target: string | undefined;
  let notifyXmsg = true;

  for (let i = 0; i < tokens.length; i++) {
    const token = tokens[i];
    if (token === "--no-xmsg") {
      notifyXmsg = false;
    } else if (token === "--to" && tokens[i + 1]) {
      target = tokens[++i];
    } else if (token.startsWith("--to=")) {
      target = token.slice("--to=".length);
    } else if (!token.startsWith("-") && !slug) {
      slug = token;
    }
  }
  return { slug, target, notifyXmsg };
}

export default function limitHandoff(pi: ExtensionAPI) {
  let pendingLimitError: { message: string; timestamp: number } | undefined;
  let lastHandledTimestamp = 0;
  const enabled = process.env.PATH?.split(":").some(dir => dir && existsSync(join(dir, "agent-retry")));
  let waiting: ReturnType<typeof spawn> | undefined;
  const cancel = () => {
    waiting?.kill();
    waiting = undefined;
    pendingLimitError = undefined;
  };
  pi.on("agent_start", cancel);
  pi.on("session_shutdown", cancel);
  pi.on("session_start", cancel);
  pi.on("model_select", cancel);

  function retry(ctx: ExtensionContext, error: { message: string; timestamp: number }) {
    if (!enabled || !ctx.hasUI || !ctx.model || ctx.hasPendingMessages()) return;
    const sid = ctx.sessionManager.getSessionId();
    waiting?.kill();
    const guard = (globalThis as any)[Symbol.for("pi-goal-loop.retry")];
    const allowed = guard?.();
    const child = spawn("agent-retry", ["wait", "pi", sid], {
      cwd: ctx.cwd, stdio: ["pipe", "pipe", "ignore"],
    });
    waiting = child;
    child.on("error", () => {
      if (waiting === child) waiting = undefined;
    });
    child.stdin.on("error", () => {});
    child.stdin.end(JSON.stringify({ at: error.timestamp, error: error.message, provider: ctx.model.provider }));
    let prompt = "";
    child.stdout.setEncoding("utf8").on("data", chunk => { prompt += chunk; });
    child.on("close", code => {
      if (waiting !== child) return;
      waiting = undefined;
      if (code !== 0 || !prompt.trim() || !ctx.isIdle() || ctx.hasPendingMessages()) return;
      if (sid !== ctx.sessionManager.getSessionId() || (allowed && !allowed())) return;
      pi.sendUserMessage(prompt.trim(), { deliverAs: "followUp" });
    });
  }

  pi.events?.on("goal:quota", ({ ctx, message }) => {
    retry(ctx, { timestamp: Date.now(), message });
  });

  pi.on("message_end", (event) => {
    const msg = event?.message as { role?: string; stopReason?: string; errorMessage?: string; timestamp?: number } | undefined;
    if (!msg || msg.role !== "assistant") return;
    if (msg.stopReason === "error" && isUsageLimitError(msg.errorMessage)) {
      pendingLimitError = {
        message: msg.errorMessage!,
        timestamp: typeof msg.timestamp === "number" ? msg.timestamp : Date.now(),
      };
    } else {
      pendingLimitError = undefined;
    }
  });

  pi.on("agent_settled", (event, ctx) => {
    if (event.aborted) return cancel();
    if (!pendingLimitError || pendingLimitError.timestamp <= lastHandledTimestamp) return;
    const error = pendingLimitError;
    lastHandledTimestamp = error.timestamp;
    pendingLimitError = undefined;

    retry(ctx, error);
    try {
      const result = writeLimitHandoff(ctx, {
        slug: "auto-limit",
        trigger: "usage-limit",
        errorMessage: error.message,
        notifyXmsg: !enabled,
      });
      const peerNote = waiting ? " Checking reset time for this session." : result.xmsg.sent
        ? ` Pinged ${result.xmsg.recipient} via xmsg.`
        : ` Resume: ./scripts/handover.sh --file ${result.relativePath} agy`;
      ctx.ui?.notify?.(`Usage limit hit — wrote ${result.relativePath}.${peerNote}`, "warning");
    } catch {
      // Never crash session settlement on best-effort handoff.
    }
  });

  pi.registerCommand("handover", {
    description: "Write a zero-LLM handoff to .local/handoff/<slug>.md and notify a live xmsg peer if present",
    handler: async (args, ctx) => {
      const parsed = parseHandoverArgs(args);
      const result = writeLimitHandoff(ctx, {
        slug: parsed.slug ?? "auto-limit",
        trigger: "manual",
        target: parsed.target,
        notifyXmsg: parsed.notifyXmsg,
      });
      const peerNote = result.xmsg.sent
        ? `Notified ${result.xmsg.recipient} via xmsg.`
        : `Resume: ./scripts/handover.sh --file ${result.relativePath} agy`;
      ctx.ui?.notify?.(`Wrote ${result.relativePath}. ${peerNote}`, "info");
    },
  });
}
