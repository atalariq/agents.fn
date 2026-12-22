// Model router — virtual models that route each request by phase.
//
// Registers one virtual model per profile (`router/<profile>`): `auto` by
// default, plus the explicit `openai` preset. Each profile owns a tier
// table whose tiers are ordered candidate chains:
//   "chain": [[samePriorityA, samePriorityB], [fallbackC]]
// `A / B` inside one group are interchangeable; later groups are fallbacks
// (`>`). A tier does not have to stop at three: add as many tiers as needed.
//
// Built on Pi's virtual-model API (`registerVirtualModel`) and the tier idea
// of yeliu84/pi-model-router. Config: `<agentDir>/extensions/model-router/config.json`.
//
// The active profile picks a phase from router state on the session branch
// (follows `/tree` and survives compaction). Planning goes to the frontier
// tier, implementation to the cheap tier, and each candidate carries its own
// thinking level (automatic reasoning effort). The selected virtual thinking
// level is a ceiling: dispatch is min(candidate thinking, selected level).
//
// A user turn is classified into a phase by Pi's classifier models (for
// example Jev from opencode-go) when one is available; when none is available
// or the call fails, deterministic keyword/threshold heuristics decide.
// Continuations and retries keep the previous physical model and thinking
// (prompt-cache safety). A `retry` stays pinned to the failed dispatch.
// After the first successful `edit`/`write` in planning, the next continuation
// switches to the implementation tier once. Read-only signals from other
// extensions also switch continuations: an active pi-goal-loop goal or a
// pi-intercom `custom_message` wake -> implementation; an open pi-tasklist
// list -> implementation unless the state is still planning.
//
// While a virtual profile is the active model, a one-line widget above the
// editor names the physical model, thinking level, and phase of the most
// recent routed request (`router/auto → opencode-go/deepseek-v4.1-flash · high · implementation`).
// It shows a pending line before the first request and clears when a
// physical model is selected instead. Painting is best effort: a widget
// failure never breaks routing.

import { readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import type { Message } from "@earendil-works/pi-ai";
import type {
  ExtensionAPI,
  ExtensionContext,
  ModelRoute,
  ModelRouteRequest,
} from "@earendil-works/pi-coding-agent";

export const THINKING_ORDER = ["off", "minimal", "low", "medium", "high", "xhigh", "max"] as const;
export type ThinkingLevel = (typeof THINKING_ORDER)[number];
export type Phase = "planning" | "implementation" | "quick" | "review" | "heavy";

export interface Candidate {
  model: string;
  thinking: ThinkingLevel;
}

/** Ordered candidate groups: interchangeable within a group, later groups are fallbacks. */
export interface TierConfig {
  chain: Candidate[][];
}

export interface ProfileConfig {
  name: string;
  tiers: Record<string, TierConfig>;
}

export interface ClassifierConfig {
  enabled: boolean;
  /** `auto` picks the first authenticated classifier model, or `provider/model` pins one. */
  model: string;
  /** `auto` tries these `provider/model` classifier ids in order before any other available one. */
  prefer: string[];
  timeoutMs: number;
  labels: Record<Phase, string>;
}

export interface RouterConfig {
  provider: string;
  thinkingLevels: ThinkingLevel[];
  profiles: Record<string, ProfileConfig>;
  routes: {
    planning: string;
    implementation: string;
    quick: string;
    review: string;
    heavy: string;
    direct: string;
  };
  thresholds: { quickMaxChars: number; planMinChars: number };
  keywords: { plan: string[]; review: string[]; heavy: string[]; approve: string[] };
  classifier: ClassifierConfig;
}

export interface RouterState {
  phase: Phase;
}

export type CapacityNotice = "stay" | "compact_first";

export interface RouterRoute extends ModelRoute<RouterState> {
  capacity?: CapacityNotice;
}

export const ROUTER_WIDGET_KEY = "model-router";
const CONTEXT_RESERVE_TOKENS = 16_384;

const PHASES: readonly Phase[] = ["planning", "implementation", "quick", "review", "heavy"];
const ROUTE_KEYS = ["planning", "implementation", "quick", "review", "heavy", "direct"] as const;

// The `auto` preset is the OpenCode Go lane: 1M-context deepseek-v4.1-flash in
// every tier, with the tier choosing the thinking level. OpenAI models remain
// behind the explicit `openai` preset so a route never jumps from a 1M window
// to 272K mid-session.
const AUTO_TIERS: Record<string, TierConfig> = {
  quick: {
    chain: [[{ model: "opencode-go/deepseek-v4.1-flash", thinking: "low" }]],
  },
  plan: {
    chain: [[{ model: "opencode-go/deepseek-v4.1-flash", thinking: "high" }]],
  },
  implement: {
    chain: [[{ model: "opencode-go/deepseek-v4.1-flash", thinking: "high" }]],
  },
  review: {
    chain: [[{ model: "opencode-go/deepseek-v4.1-flash", thinking: "max" }]],
  },
  heavy: {
    chain: [[{ model: "opencode-go/deepseek-v4.1-flash", thinking: "max" }]],
  },
};

const OPENAI_TIERS: Record<string, TierConfig> = {
  quick: {
    chain: [[{ model: "openai/gpt-6.1-terra", thinking: "medium" }]],
  },
  plan: {
    chain: [
      [{ model: "openai/gpt-6.1-terra", thinking: "high" }],
      [{ model: "openai/gpt-6.2-sol", thinking: "medium" }],
      [{ model: "openai/gpt-6.3-astra", thinking: "high" }],
    ],
  },
  implement: {
    chain: [
      [{ model: "openai/gpt-6.1-terra", thinking: "medium" }],
      [{ model: "openai/gpt-6.2-sol", thinking: "medium" }],
    ],
  },
  review: {
    chain: [
      [{ model: "openai/gpt-6.1-terra", thinking: "high" }],
      [{ model: "openai/gpt-6.2-sol", thinking: "medium" }],
      [{ model: "openai/gpt-6.3-astra", thinking: "high" }],
    ],
  },
  heavy: {
    chain: [
      [{ model: "openai/gpt-6.1-terra", thinking: "high" }],
      [{ model: "openai/gpt-6.2-sol", thinking: "high" }],
      [{ model: "openai/gpt-6.3-astra", thinking: "high" }],
    ],
  },
};

const DEFAULT_CLASSIFIER: ClassifierConfig = {
  enabled: true,
  model: "auto",
  prefer: ["opencode-go/jev-1.14", "typesafe/jev-latest"],
  timeoutMs: 5000,
  labels: {
    planning:
      "Design, architecture, planning, investigation, or a complex or ambiguous request that needs thought before edits",
    implementation:
      "Changing code or files: implementing, fixing, refactoring, debugging, migrating, or continuing hands-on work",
    quick: "A short factual question, lookup, or explanation that needs neither planning nor edits",
    review: "Reviewing, auditing, or checking existing work, a diff, or a plan for problems",
    heavy:
      "Heavy or high-trust work: creating or editing agent skills (SKILL.md) and agent rules, security review, credentials, secrets, policies, or other tasks that need the strongest models (gpt-6.1-terra or gpt-6.2-sol)",
  },
};

export const DEFAULT_CONFIG: RouterConfig = {
  provider: "router",
  thinkingLevels: ["low", "medium", "high", "xhigh", "max"],
  profiles: {
    auto: { name: "Auto (OpenCode Go)", tiers: AUTO_TIERS },
    openai: { name: "OpenAI preset", tiers: OPENAI_TIERS },
  },
  routes: {
    planning: "plan",
    implementation: "implement",
    quick: "quick",
    review: "review",
    heavy: "heavy",
    direct: "quick",
  },
  thresholds: { quickMaxChars: 80, planMinChars: 220 },
  keywords: {
    plan: [
      "plan",
      "design",
      "architect",
      "architecture",
      "investigate",
      "explore",
      "analyse",
      "analyze",
      "compare",
      "strategy",
      "rencana",
      "rancang",
      "arsitektur",
      "teliti",
      "analisis",
      "evaluasi",
    ],
    review: ["review", "audit", "periksa", "tinjau"],
    heavy: [
      "skill",
      "skills",
      "skill.md",
      "agent skill",
      "agent skills",
      "agent rule",
      "agent rules",
      "security",
      "credential",
      "credentials",
      "secret",
      "secrets",
      "trust",
    ],
    approve: [
      "ok",
      "okay",
      "yes",
      "yep",
      "go",
      "go ahead",
      "do it",
      "proceed",
      "lanjut",
      "kerjakan",
      "gas",
      "laksanakan",
      "setuju",
    ],
  },
  classifier: DEFAULT_CLASSIFIER,
};

function isThinkingLevel(value: unknown): value is ThinkingLevel {
  return typeof value === "string" && (THINKING_ORDER as readonly string[]).includes(value);
}

function isPhase(value: unknown): value is Phase {
  return typeof value === "string" && (PHASES as readonly string[]).includes(value);
}

function stringList(value: unknown, fallback: string[]): string[] {
  if (!Array.isArray(value)) return fallback;
  return value.filter((item): item is string => typeof item === "string" && item.trim().length > 0);
}

function textOr(value: unknown, fallback: string): string {
  return typeof value === "string" && value.trim() ? value.trim() : fallback;
}

function positiveNumber(value: unknown, fallback: number): number {
  return typeof value === "number" && Number.isFinite(value) && value > 0 ? value : fallback;
}

function routesFrom(value: unknown, base: RouterConfig["routes"]): RouterConfig["routes"] {
  if (!value || typeof value !== "object" || Array.isArray(value)) return base;
  const record = value as Record<string, unknown>;
  const routes = { ...base };
  for (const key of ROUTE_KEYS) {
    const name = record[key];
    if (typeof name === "string" && name.trim()) routes[key] = name.trim();
  }
  return routes;
}

function candidatesFrom(value: unknown): Candidate[] | undefined {
  if (!Array.isArray(value)) return undefined;
  const candidates: Candidate[] = [];
  for (const item of value) {
    if (!item || typeof item !== "object") continue;
    const { model, thinking } = item as { model?: unknown; thinking?: unknown };
    if (typeof model === "string" && model.trim() && isThinkingLevel(thinking)) {
      candidates.push({ model: model.trim(), thinking });
    }
  }
  return candidates.length ? candidates : undefined;
}

function tierFrom(value: unknown): TierConfig | undefined {
  if (!value || typeof value !== "object" || Array.isArray(value)) return undefined;
  const record = value as { chain?: unknown; model?: unknown; thinking?: unknown };
  const chain: Candidate[][] = [];
  if (Array.isArray(record.chain)) {
    for (const group of record.chain) {
      const candidates = candidatesFrom(group);
      if (candidates) chain.push(candidates);
    }
  }
  if (chain.length === 0) {
    // Legacy single-candidate tier: { model, thinking }.
    const legacy = candidatesFrom([{ model: record.model, thinking: record.thinking }]);
    if (legacy) chain.push(legacy);
  }
  return chain.length ? { chain } : undefined;
}

function tiersFrom(value: unknown, base: Record<string, TierConfig>): Record<string, TierConfig> {
  if (!value || typeof value !== "object" || Array.isArray(value)) return base;
  const tiers = { ...base };
  for (const [name, rawTier] of Object.entries(value)) {
    const tier = tierFrom(rawTier);
    if (tier) tiers[name] = tier;
  }
  return tiers;
}

function profileFrom(value: unknown, name: string, base: ProfileConfig): ProfileConfig {
  if (!value || typeof value !== "object" || Array.isArray(value)) return base;
  const record = value as { name?: unknown; tiers?: unknown };
  const tiers = tiersFrom(record.tiers, base.tiers);
  const fallbackTiers = DEFAULT_CONFIG.profiles.auto.tiers;
  for (const key of ROUTE_KEYS) {
    const tierName = DEFAULT_CONFIG.routes[key];
    if (!tiers[tierName] && fallbackTiers[tierName]) tiers[tierName] = fallbackTiers[tierName];
  }
  return { name: textOr(record.name, base.name ?? name), tiers };
}

function profilesFrom(value: unknown, base: RouterConfig["profiles"]): RouterConfig["profiles"] {
  if (!value || typeof value !== "object" || Array.isArray(value)) return base;
  const profiles: RouterConfig["profiles"] = { ...base };
  for (const [name, rawProfile] of Object.entries(value)) {
    const template = base[name] ?? DEFAULT_CONFIG.profiles.auto;
    profiles[name] = profileFrom(rawProfile, name, template);
  }
  return profiles;
}

function classifierFrom(value: unknown, base: ClassifierConfig): ClassifierConfig {
  if (!value || typeof value !== "object" || Array.isArray(value)) return base;
  const record = value as Partial<ClassifierConfig>;
  const labels: ClassifierConfig["labels"] = { ...base.labels };
  if (record.labels && typeof record.labels === "object" && !Array.isArray(record.labels)) {
    for (const phase of PHASES) {
      const label = (record.labels as Record<string, unknown>)[phase];
      if (typeof label === "string" && label.trim()) labels[phase] = label.trim();
    }
  }
  return {
    enabled: typeof record.enabled === "boolean" ? record.enabled : base.enabled,
    model: textOr(record.model, base.model),
    prefer: stringList(record.prefer, base.prefer),
    timeoutMs: positiveNumber(record.timeoutMs, base.timeoutMs),
    labels,
  };
}

export function mergeConfig(base: RouterConfig, raw: unknown): RouterConfig {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return base;
  const r = raw as Partial<RouterConfig> & { tiers?: unknown };
  const levels = stringList(r.thinkingLevels, base.thinkingLevels).filter(isThinkingLevel);
  const thresholdsRaw = r.thresholds && typeof r.thresholds === "object" ? r.thresholds : undefined;
  const keywordsRaw = r.keywords && typeof r.keywords === "object" ? r.keywords : undefined;
  let profiles = base.profiles;
  if (r.profiles && typeof r.profiles === "object" && !Array.isArray(r.profiles)) {
    profiles = profilesFrom(r.profiles, base.profiles);
  } else if (r.tiers) {
    // Legacy flat config: treat top-level tiers as the `auto` profile.
    profiles = {
      ...base.profiles,
      auto: {
        name: base.profiles.auto?.name ?? "Auto (router)",
        tiers: tiersFrom(r.tiers, base.profiles.auto?.tiers ?? AUTO_TIERS),
      },
    };
  }
  return {
    provider: textOr(r.provider, base.provider),
    thinkingLevels: levels.length ? levels : base.thinkingLevels,
    profiles,
    routes: routesFrom(r.routes, base.routes),
    thresholds: {
      quickMaxChars: positiveNumber(thresholdsRaw?.quickMaxChars, base.thresholds.quickMaxChars),
      planMinChars: positiveNumber(thresholdsRaw?.planMinChars, base.thresholds.planMinChars),
    },
    keywords: {
      plan: stringList(keywordsRaw?.plan, base.keywords.plan),
      review: stringList(keywordsRaw?.review, base.keywords.review),
      heavy: stringList(keywordsRaw?.heavy, base.keywords.heavy),
      approve: stringList(keywordsRaw?.approve, base.keywords.approve),
    },
    classifier: classifierFrom(r.classifier, base.classifier),
  };
}

export function configFile(): string {
  const agentDir = process.env.PI_CODING_AGENT_DIR ?? join(homedir(), ".pi/agent");
  return join(agentDir, "extensions", "model-router", "config.json");
}

export function loadConfig(path: string = configFile()): RouterConfig {
  try {
    return mergeConfig(DEFAULT_CONFIG, JSON.parse(readFileSync(path, "utf8")));
  } catch {
    return DEFAULT_CONFIG;
  }
}

function profileOf(cfg: RouterConfig, profileName: string): ProfileConfig {
  const profile = cfg.profiles[profileName] ?? cfg.profiles.auto ?? Object.values(cfg.profiles)[0];
  if (!profile) throw new Error("model-router: config has no usable profile");
  return profile;
}

function phaseTierName(cfg: RouterConfig, profile: ProfileConfig, phase: Phase): string {
  const name = cfg.routes[phase] ?? phase;
  if (profile.tiers[name]) return name;
  return Object.keys(profile.tiers)[0] ?? name;
}

function stateFor(phase: Phase): RouterState {
  return { phase };
}

export function effectiveThinking(thinking: ThinkingLevel, selected: ThinkingLevel): ThinkingLevel {
  const ceiling = THINKING_ORDER.indexOf(selected);
  const wanted = THINKING_ORDER.indexOf(thinking);
  if (ceiling < 0 || wanted < 0) return thinking;
  return THINKING_ORDER[Math.min(wanted, ceiling)] ?? thinking;
}

function splitModelRef(ref: string): [string, string] | undefined {
  const at = ref.indexOf("/");
  if (at <= 0 || at === ref.length - 1) return undefined;
  return [ref.slice(0, at), ref.slice(at + 1)];
}

function findModel(ctx: ExtensionContext, ref: string) {
  const split = splitModelRef(ref);
  if (!split) return undefined;
  try {
    return ctx.modelRegistry.find(split[0], split[1]);
  } catch {
    return undefined;
  }
}

/** A virtual model cannot route to another virtual model, and a model without credentials fails the request. */
function isUsableModel<T extends { api?: string }>(ctx: ExtensionContext, model: T | undefined): model is T {
  if (!model) return false;
  if (model.api === "pi-virtual") return false;
  const registry = ctx.modelRegistry as { hasConfiguredAuth?: (candidate: unknown) => boolean };
  if (typeof registry.hasConfiguredAuth === "function") {
    try {
      return registry.hasConfiguredAuth(model);
    } catch {
      return true;
    }
  }
  return true;
}

function activeContextTokens(ctx: ExtensionContext): number | undefined {
  const getUsage = (ctx as { getContextUsage?: () => { tokens?: unknown } | undefined }).getContextUsage;
  if (typeof getUsage !== "function") return undefined;
  try {
    const tokens = getUsage.call(ctx)?.tokens;
    return typeof tokens === "number" && Number.isFinite(tokens) && tokens > 0 ? tokens : undefined;
  } catch {
    return undefined;
  }
}

function modelContextWindow(model: { contextWindow?: unknown } | undefined): number | undefined {
  const window = model?.contextWindow;
  return typeof window === "number" && Number.isFinite(window) && window > 0 ? window : undefined;
}

function fitsContext(
  ctx: ExtensionContext,
  model: { contextWindow?: unknown } | undefined,
  tokens: number | undefined = activeContextTokens(ctx),
): boolean {
  const window = modelContextWindow(model);
  if (!window || tokens === undefined) return true;
  return tokens <= Math.max(0, window - CONTEXT_RESERVE_TOKENS);
}

function usableForTier(ctx: ExtensionContext, tier: TierConfig) {
  const tokens = activeContextTokens(ctx);
  let largest: { model: NonNullable<ReturnType<typeof findModel>>; thinking: ThinkingLevel; fits: boolean } | undefined;
  let largestWindow = -1;
  for (const group of tier.chain) {
    for (const candidate of group) {
      const model = findModel(ctx, candidate.model);
      if (!isUsableModel(ctx, model)) continue;
      const fits = fitsContext(ctx, model, tokens);
      if (fits) return { model, thinking: candidate.thinking, fits };
      const window = modelContextWindow(model) ?? 0;
      if (!largest || window > largestWindow) {
        largest = { model, thinking: candidate.thinking, fits };
        largestWindow = window;
      }
    }
  }
  return largest;
}

function textOf(content: unknown): string {
  if (typeof content === "string") return content;
  if (!Array.isArray(content)) return "";
  return content
    .filter(
      (block): block is { type: string; text: string } =>
        Boolean(block) && typeof block === "object" && (block as { type?: unknown }).type === "text",
    )
    .map((block) => block.text ?? "")
    .join("\n");
}

export function lastUserText(messages: readonly Message[]): string {
  for (let i = messages.length - 1; i >= 0; i--) {
    const message = messages[i];
    if (message?.role === "user") return textOf(message.content);
  }
  return "";
}

/** Whether a tool call since the last user message edited a file successfully. */
export function editedThisTurn(messages: readonly Message[]): boolean {
  let start = 0;
  for (let i = messages.length - 1; i >= 0; i--) {
    if (messages[i]?.role === "user") {
      start = i + 1;
      break;
    }
  }
  for (let i = start; i < messages.length; i++) {
    const message = messages[i];
    if (
      message?.role === "toolResult" &&
      (message.toolName === "edit" || message.toolName === "write") &&
      !message.isError
    ) {
      return true;
    }
  }
  return false;
}

function branchOf(ctx: ExtensionContext): unknown[] | undefined {
  try {
    const branch = ctx.sessionManager?.getBranch?.();
    return Array.isArray(branch) ? branch : undefined;
  } catch {
    return undefined;
  }
}

/** pi-goal-loop stores its goal as a custom `goal` entry on the branch. */
export function goalActive(ctx: ExtensionContext): boolean {
  const branch = branchOf(ctx);
  if (branch) {
    let last: unknown;
    let seen = false;
    for (const entry of branch) {
      const item = entry as { type?: string; customType?: string; data?: unknown };
      if (item?.type === "custom" && item.customType === "goal") {
        last = item.data;
        seen = true;
      }
    }
    if (seen) return Boolean(last);
  }
  try {
    const probe = (globalThis as Record<PropertyKey, unknown>)[Symbol.for("pi-goal-loop.active")];
    if (typeof probe === "function") return Boolean((probe as () => unknown)());
  } catch {
    // best effort only
  }
  return false;
}

function todosOpenFromToolResult(details: unknown): boolean | undefined {
  const todos = details && typeof details === "object" ? (details as { todos?: unknown }).todos : undefined;
  if (!Array.isArray(todos)) return undefined;
  return todos.some((todo) => {
    const status = todo && typeof todo === "object" ? (todo as { status?: unknown }).status : undefined;
    return status !== "completed";
  });
}

/** pi-tasklist keeps its list in the latest successful `todo` tool result. */
export function hasOpenTodos(messages: readonly Message[], ctx: ExtensionContext): boolean {
  const branch = branchOf(ctx);
  if (branch) {
    let open: boolean | undefined;
    for (const entry of branch) {
      const item = entry as { type?: string; message?: Record<string, unknown>; customType?: string; data?: unknown };
      if (item?.type === "custom" && item.customType === "tasklist" && (item.data as { cleared?: unknown } | null)?.cleared === true) {
        open = false;
        continue;
      }
      if (item?.type !== "message") continue;
      const message = item.message;
      if (!message || message.role !== "toolResult" || message.toolName !== "todo" || message.isError) continue;
      const result = todosOpenFromToolResult(message.details);
      if (result !== undefined) open = result;
    }
    if (open !== undefined) return open;
  }
  for (let i = messages.length - 1; i >= 0; i--) {
    const message = messages[i];
    if (message?.role !== "toolResult" || message.toolName !== "todo" || message.isError) continue;
    const result = todosOpenFromToolResult((message as { details?: unknown }).details);
    if (result !== undefined) return result;
  }
  return false;
}

/** Cross-session message wakes (xmsg `[xmsg]` envelopes or legacy intercom prompts) stay on implementation. */
export function isIntercomPrompt(text: string): boolean {
  const trimmed = text.trim();
  return trimmed.startsWith("[xmsg]") || trimmed === "New intercom message above." || trimmed.startsWith("**From ");
}

function latestBranchEntry(ctx: ExtensionContext): Record<string, unknown> | undefined {
  const branch = branchOf(ctx);
  if (!branch?.length) return undefined;
  const last = branch[branch.length - 1];
  return last && typeof last === "object" ? (last as Record<string, unknown>) : undefined;
}

/** On Pi 1.10 a custom message wakes the agent as a continuation; pi-intercom sends customType `intercom_message`. */
function intercomWake(ctx: ExtensionContext): boolean {
  const last = latestBranchEntry(ctx);
  return last?.type === "custom_message" && last.customType === "intercom_message";
}

/** A message with many lines is usually a pasted log or stack trace, not a planning brief. */
function isBriefLike(text: string): boolean {
  return text.split("\n").length <= 8;
}

function escapeRegExp(word: string): string {
  return word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function matchesAny(text: string, words: readonly string[]): boolean {
  for (const word of words) {
    if (!word) continue;
    const pattern = new RegExp(`(^|[^a-z0-9])${escapeRegExp(word.toLowerCase())}($|[^a-z0-9])`, "i");
    if (pattern.test(text)) return true;
  }
  return false;
}

function isShortQuestion(text: string, maxChars: number): boolean {
  const trimmed = text.trim().toLowerCase();
  if (!trimmed || trimmed.length > maxChars) return false;
  if (trimmed.endsWith("?")) return true;
  return /^(what|why|how|where|when|who|which|can|could|should|does|do|is|are|explain|describe|show me|apa|kenapa|mengapa|bagaimana|gimana|dimana|di mana|kapan|siapa|mana|bisakah)\b/.test(
    trimmed,
  );
}

/** Deterministic fallback when no classifier model is available or it returns nothing usable. */
export function decideUserTurn(
  text: string,
  messages: readonly Message[],
  ctx: ExtensionContext,
  cfg: RouterConfig,
  state: RouterState | undefined,
): RouterState {
  const trimmed = text.trim();
  const lower = trimmed.toLowerCase();
  if (isIntercomPrompt(trimmed)) return stateFor("implementation");
  if (state?.phase === "planning" && trimmed.length <= 80 && matchesAny(lower, cfg.keywords.approve)) {
    return stateFor("implementation");
  }
  if (matchesAny(lower, cfg.keywords.heavy)) return stateFor("heavy");
  if (matchesAny(lower, cfg.keywords.review)) return stateFor("review");
  if (matchesAny(lower, cfg.keywords.plan)) return stateFor("planning");
  if (goalActive(ctx) || hasOpenTodos(messages, ctx)) return stateFor("implementation");
  if (state?.phase === "planning") {
    if (editedThisTurn(messages)) return stateFor("implementation");
    return stateFor("planning");
  }
  if (isShortQuestion(lower, cfg.thresholds.quickMaxChars)) return stateFor("quick");
  if (trimmed.length >= cfg.thresholds.planMinChars && isBriefLike(trimmed)) {
    return stateFor("planning");
  }
  return stateFor("implementation");
}

/** Why the next request after the previous one must use a phase, or undefined to keep the previous model. */
export function continuationPhase(
  messages: readonly Message[],
  ctx: ExtensionContext,
  state: RouterState | undefined,
): Phase | undefined {
  if (state?.phase === "planning" && editedThisTurn(messages)) return "implementation";
  if (intercomWake(ctx) || goalActive(ctx)) return "implementation";
  if (state?.phase !== "planning" && hasOpenTodos(messages, ctx)) return "implementation";
  return undefined;
}

type UsageApi = Pick<ExtensionAPI, "appendUsage">;

async function resolveClassifierModel(
  ctx: ExtensionContext,
  cfg: ClassifierConfig,
): Promise<{ provider: string; id: string } | undefined> {
  const registry = ctx.modelRegistry as {
    findOfType?: (type: string, provider: string, id: string) => { provider?: string; id?: string } | undefined;
    getAvailableOfType?: (
      type: string,
      provider?: string,
      options?: { signal?: AbortSignal },
    ) => Promise<readonly { provider?: string; id?: string }[]>;
  };
  const usable = (model: { provider?: string; id?: string } | undefined) =>
    Boolean(model) && isUsableModel(ctx, model as { api?: string });
  if (cfg.model !== "auto") {
    const split = splitModelRef(cfg.model);
    if (!split) return undefined;
    const model = registry.findOfType?.("classifier", split[0], split[1]);
    return usable(model) ? (model as { provider: string; id: string }) : undefined;
  }
  for (const ref of cfg.prefer) {
    const split = splitModelRef(ref);
    if (!split) continue;
    const model = registry.findOfType?.("classifier", split[0], split[1]);
    if (usable(model)) return model as { provider: string; id: string };
  }
  try {
    const available = (await registry.getAvailableOfType?.("classifier", undefined)) ?? [];
    const first = available.find((model) => usable(model));
    if (first) return first as { provider: string; id: string };
  } catch {
    // no classifier available; heuristics take over
  }
  return undefined;
}

async function classifyPhase(
  text: string,
  ctx: ExtensionContext,
  cfg: RouterConfig,
  signal: AbortSignal | undefined,
  api?: UsageApi,
): Promise<Phase | undefined> {
  const classifierCfg = cfg.classifier;
  if (!classifierCfg.enabled) return undefined;
  const picked = await resolveClassifierModel(ctx, classifierCfg);
  if (!picked) return undefined;
  const registry = ctx.modelRegistry as {
    classify: (
      model: unknown,
      context: {
        state: Record<string, string>;
        questions: Record<string, { type: "choice"; instructions: string; criteria: Record<string, string> }>;
      },
      options: { signal?: AbortSignal },
    ) => Promise<{
      answers: Record<string, unknown>;
      stopReason?: string;
      provider?: string;
      model?: string;
      usage?: Parameters<ExtensionAPI["appendUsage"]>[0]["usage"];
    }>;
  };
  const model = (ctx.modelRegistry as { findOfType?: (type: string, provider: string, id: string) => unknown }).findOfType?.(
    "classifier",
    String(picked.provider),
    String(picked.id),
  );
  if (!model) return undefined;
  const timeout = AbortSignal.timeout(classifierCfg.timeoutMs);
  const combined = signal ? AbortSignal.any([signal, timeout]) : timeout;
  try {
    const result = await registry.classify(
      model,
      {
        state: { prompt: text.slice(0, 16_000) },
        questions: {
          phase: {
            type: "choice",
            instructions: "Which work phase best matches the user's latest message?",
            criteria: { ...classifierCfg.labels },
          },
        },
      },
      { signal: combined },
    );
    if (result.stopReason !== "stop") return undefined;
    const answer = result.answers.phase as { type?: string; choice?: unknown } | undefined;
    if (answer?.type !== "choice" || !isPhase(answer.choice)) return undefined;
    if (result.usage && api?.appendUsage) {
      try {
        api.appendUsage({
          kind: "router-classifier",
          provider: result.provider ?? picked.provider,
          model: result.model ?? picked.id,
          usage: result.usage,
          note: "model-router phase",
        });
      } catch {
        // usage accounting is best effort
      }
    }
    return answer.choice;
  } catch {
    return undefined;
  }
}

function routeToTier(
  ctx: ExtensionContext,
  cfg: RouterConfig,
  profileName: string,
  tierName: string,
  selected: ThinkingLevel,
  state: RouterState | undefined,
  previous?: ModelRoute<RouterState>,
): RouterRoute {
  const profile = profileOf(cfg, profileName);
  const tier = profile.tiers[tierName];
  if (!tier) throw new Error(`model-router: profile "${profileName}" has no tier "${tierName}"`);
  const candidate = usableForTier(ctx, tier);
  if (!candidate) {
    throw new Error(`model-router: no available model for profile "${profileName}" tier "${tierName}"`);
  }
  if (!candidate.fits) {
    if (previous?.model && isUsableModel(ctx, previous.model) && fitsContext(ctx, previous.model)) {
      return {
        model: previous.model,
        thinkingLevel: previous.thinkingLevel ?? selected,
        state,
        capacity: "stay",
      };
    }
  }
  const route: RouterRoute = {
    model: candidate.model,
    thinkingLevel: effectiveThinking(candidate.thinking, selected),
    state,
  };
  if (!candidate.fits) route.capacity = "compact_first";
  return route;
}

function routeTo(
  ctx: ExtensionContext,
  cfg: RouterConfig,
  profileName: string,
  phase: Phase,
  selected: ThinkingLevel,
  state: RouterState | undefined,
  previous?: ModelRoute<RouterState>,
): RouterRoute {
  const profile = profileOf(cfg, profileName);
  return routeToTier(ctx, cfg, profileName, phaseTierName(cfg, profile, phase), selected, state, previous);
}

function directTierName(cfg: RouterConfig, profileName: string): string {
  const profile = profileOf(cfg, profileName);
  const name = cfg.routes.direct;
  if (name && profile.tiers[name]) return name;
  return phaseTierName(cfg, profile, "quick");
}

export async function routeRequest(
  request: ModelRouteRequest<RouterState>,
  ctx: ExtensionContext,
  cfg: RouterConfig,
  profileName: string = Object.keys(cfg.profiles)[0] ?? "auto",
  api?: UsageApi,
): Promise<RouterRoute> {
  const selected = request.thinkingLevel;
  if (request.reason === "direct") {
    return routeToTier(ctx, cfg, profileName, directTierName(cfg, profileName), selected, undefined);
  }

  const state = request.state;

  if (request.reason === "retry") {
    const failed = request.failed ?? request.previous;
    if (failed?.model) {
      return {
        model: failed.model,
        thinkingLevel: failed.thinkingLevel ?? selected,
      };
    }
    return routeTo(ctx, cfg, profileName, state?.phase ?? "implementation", selected, state);
  }

  if (request.reason === "continuation") {
    const forced = continuationPhase(request.messages, ctx, state);
    if (forced && state?.phase !== forced) {
      return routeTo(ctx, cfg, profileName, forced, selected, { phase: forced }, request.previous);
    }
    const sticky = request.previous;
    if (sticky?.model) {
      return {
        model: sticky.model,
        thinkingLevel: sticky.thinkingLevel ?? selected,
      };
    }
    return routeTo(ctx, cfg, profileName, state?.phase ?? "implementation", selected, state, request.previous);
  }

  // reason === "user"
  const text = lastUserText(request.messages);
  const trimmed = text.trim();
  const lower = trimmed.toLowerCase();
  let decision: RouterState;
  if (isIntercomPrompt(trimmed)) {
    decision = stateFor("implementation");
  } else if (state?.phase === "planning" && trimmed.length <= 80 && matchesAny(lower, cfg.keywords.approve)) {
    decision = stateFor("implementation");
  } else {
    const classified = await classifyPhase(text, ctx, cfg, request.signal, api);
    decision = classified
      ? stateFor(classified)
      : decideUserTurn(text, request.messages, ctx, cfg, state);
  }
  const changed = !state || state.phase !== decision.phase;
  return routeTo(ctx, cfg, profileName, decision.phase, selected, changed ? decision : undefined, request.previous);
}

function modelRef(model: { provider?: string; id?: string } | undefined): string {
  if (!model?.id) return "unknown";
  return model.provider ? `${model.provider}/${model.id}` : model.id;
}

/** One-line widget text for a routed request: profile, physical model, thinking, phase. */
export function widgetLineForRoute(
  profileName: string,
  request: Pick<ModelRouteRequest<RouterState>, "reason" | "state">,
  route: RouterRoute,
): string {
  const phase = route.state?.phase ?? request.state?.phase;
  const label = phase ?? request.reason;
  return `router/${profileName} → ${modelRef(route.model)} · ${route.thinkingLevel} · ${label}${capacityLabel(route.capacity)}`;
}

function capacityLabel(capacity: CapacityNotice | undefined): string {
  if (capacity === "stay") return " · stay (context)";
  if (capacity === "compact_first") return " · compact first";
  return "";
}

export function pendingWidgetLine(profileName: string): string {
  return `router/${profileName} → no routed model yet`;
}

function paintWidget(ctx: ExtensionContext, line: string | undefined): void {
  try {
    if (!ctx.hasUI || typeof ctx.ui?.setWidget !== "function") return;
    ctx.ui.setWidget(ROUTER_WIDGET_KEY, line ? [line] : undefined);
  } catch {
    // the widget is informational only; routing must not fail because of it
  }
}

export default function modelRouter(pi: ExtensionAPI): void {
  const cfg = loadConfig();
  let lastProfile: string | undefined;
  let lastLine: string | undefined;

  const paintForActiveModel = (ctx: ExtensionContext, model: { provider?: string; id?: string } | undefined) => {
    if (model?.provider !== cfg.provider || !model.id) {
      paintWidget(ctx, undefined);
      return;
    }
    const profileName = String(model.id);
    paintWidget(ctx, profileName === lastProfile && lastLine ? lastLine : pendingWidgetLine(profileName));
  };

  if (typeof pi.on === "function") {
    pi.on("session_start", async (_event: { reason: string }, ctx: ExtensionContext) =>
      paintForActiveModel(ctx, ctx.model));
    pi.on("model_select", async (event: { model: { provider?: string; id?: string } }, ctx: ExtensionContext) =>
      paintForActiveModel(ctx, event.model));
  }

  for (const [profileName, profile] of Object.entries(cfg.profiles)) {
    pi.registerVirtualModel<RouterState>({
      provider: cfg.provider,
      id: profileName,
      name: profile.name,
      thinkingLevels: cfg.thinkingLevels,
      route: async (request: ModelRouteRequest<RouterState>, ctx: ExtensionContext) => {
        const result = await routeRequest(request, ctx, cfg, profileName, pi);
        lastProfile = profileName;
        lastLine = widgetLineForRoute(profileName, request, result);
        paintWidget(ctx, lastLine);
        return result;
      },
    });
  }
}
