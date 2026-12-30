import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { EventEmitter } from "node:events";
import { registerHooks } from "node:module";
import { createGoalInhibitor } from "../config/pi/extensions/lib/goal-inhibitor.ts";

import { setWidgetInOrder } from "../config/pi/extensions/lib/widgets.ts";
import { recordSideCallUsage } from "../config/pi/extensions/lib/usage.ts";
import { decodeStoredRun, encodeStoredRun } from "../config/pi/extensions/analytics/storage/format.ts";
import { querySnapshot, resolveTimeRange } from "../config/pi/extensions/analytics/storage/queries.ts";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..");

test("goal inhibitor keeps one lock, releases it, and reports failures", () => {
  const children = [];
  const warnings = [];
  const spawn = (command, args) => {
    const child = new EventEmitter();
    child.stderr = new EventEmitter();
    child.stdin = { end: () => { child.released = true; } };
    children.push({ command, args, child });
    return child;
  };
  const inhibitor = createGoalInhibitor((message) => warnings.push(message), spawn, "linux");
  inhibitor.acquire();
  inhibitor.acquire();
  assert.equal(children.length, 1);
  assert.equal(children[0].command, "systemd-inhibit");
  assert.ok(children[0].args.includes("--what=sleep"));
  inhibitor.release();
  assert.equal(children[0].child.released, true);
  children[0].child.emit("exit", 0, null);
  assert.deepEqual(warnings, []);
  inhibitor.acquire();
  children[1].child.emit("error", new Error("missing"));
  assert.match(warnings[0], /missing/);
  inhibitor.acquire();
  children[2].child.stderr.emit("data", "denied");
  children[2].child.emit("exit", 1, null);
  assert.match(warnings[1], /denied/);
  createGoalInhibitor(() => assert.fail(), spawn, "darwin").acquire();
  assert.equal(children.length, 3);
});

test("goal lifecycle holds the inhibitor through checks and releases it on pause, completion, clear, and shutdown", async () => {
  const locks = [];
  globalThis.__goalInhibitorTest = locks;
  const modules = {
    "@earendil-works/pi-ai": "export const normalizeContext = x => x",
    "@earendil-works/pi-coding-agent": "export const convertToLlm = x => x",
    "@earendil-works/pi-tui": "export const truncateToWidth = x => x; export const visibleWidth = x => x.length; export const wrapTextWithAnsi = x => [x]",
    "./lib/goal-inhibitor.ts": "export const createGoalInhibitor = () => { let active = false; return { acquire() { if (!active) { active = true; globalThis.__goalInhibitorTest.push('acquire'); } }, release() { if (active) { active = false; globalThis.__goalInhibitorTest.push('release'); } } } }",
  };
  const hooks = registerHooks({ resolve(specifier, context, nextResolve) {
    if (modules[specifier]) return { url: `data:text/javascript,${encodeURIComponent(modules[specifier])}`, shortCircuit: true };
    return nextResolve(specifier, context);
  } });
  try {
    const { default: goalLoop } = await import("../config/pi/extensions/goal-loop.ts?lifecycle-test");
    const events = new Map();
    let command;
    const messages = [];
    const pi = {
      on: (name, handler) => events.set(name, handler),
      registerCommand: (_name, spec) => { command = spec.handler; },
      registerMessageRenderer: () => {},
      appendEntry: () => {},
      sendMessage: (message) => messages.push(message),
      getSettings: () => ({}),
      getThinkingLevel: () => "off",
    };
    let resolveCheck;
    const ctx = {
      mode: "test", hasUI: true, model: { id: "test" },
      hasPendingMessages: () => false,
      ui: { notify: () => {} },
      sessionManager: { getBranch: () => [], getSessionId: () => "test", buildSessionProjection: () => ({ messages: [] }) },
      modelRegistry: { find: () => undefined, streamSimple: () => ({ result: () => new Promise((resolve) => { resolveCheck = resolve; }) }) },
    };
    const emit = async (name, event = {}) => events.get(name)(event, ctx);
    const settleCheck = async (verdict) => {
      resolveCheck({ stopReason: "stop", content: [{ type: "text", text: verdict }], usage: { cost: { total: 0 } } });
      await new Promise((resolve) => setImmediate(resolve));
    };
    goalLoop(pi);
    await command("tests pass", ctx);
    await emit("agent_start");
    await emit("agent_end", { messages: [] });
    await emit("agent_settled", { aborted: false });
    assert.deepEqual(locks, ["acquire"], "lock remains held while the goal check runs");
    await settleCheck("NOT MET: still working");
    assert.deepEqual(locks, ["acquire"], "continuation retains the lock");
    await emit("agent_start");
    await emit("agent_settled", { aborted: false });
    await settleCheck("STUCK: user decision needed");
    assert.deepEqual(locks, ["acquire", "release"]);
    await emit("agent_start");
    await emit("agent_settled", { aborted: false });
    await settleCheck("MET: tests passed");
    assert.deepEqual(locks, ["acquire", "release", "acquire", "release"]);
    assert.ok(messages.some((message) => message.details.kind === "met"));
    await command("another goal", ctx);
    await command("clear", ctx);
    await command("third goal", ctx);
    await emit("agent_settled", { aborted: true });
    await emit("agent_start");
    await emit("session_shutdown", { reason: "exit" });
    assert.deepEqual(locks, ["acquire", "release", "acquire", "release", "acquire", "release", "acquire", "release", "acquire", "release"]);
  } finally {
    hooks.deregister();
    delete globalThis.__goalInhibitorTest;
  }
});

test("settings packages are pinned and unique", async () => {
  const settings = JSON.parse(await readFile(join(root, "config/pi/settings.json"), "utf8"));
  assert.ok(Array.isArray(settings.packages));
  const npmPin = /^npm:(?:@[^/]+\/)?[^@]+@\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$/;
  const gitPin = /^git:[A-Za-z0-9.-]+(?:\/[A-Za-z0-9._-]+){2,}@[0-9a-f]{40}$/;
  const isPinned = (spec) => npmPin.test(spec) || gitPin.test(spec);
  const packageName = (spec) => {
    const rawName = spec.slice(0, spec.lastIndexOf("@"));
    if (!spec.startsWith("git:")) return rawName;
    return rawName.toLowerCase().replace(/\.git$/, "");
  };
  const names = new Set();
  for (const entry of settings.packages) {
    assert.equal(typeof entry, "string");
    assert.ok(isPinned(entry), `package is not pinned to an exact npm version or full git commit SHA: ${entry}`);
    const name = packageName(entry);
    assert.ok(!names.has(name), `duplicate package: ${name}`);
    names.add(name);
  }
  for (const unpinned of [
    "git:github.com/PathGuided/modulator",
    "git:github.com/PathGuided/modulator@main",
    "git:github.com/PathGuided/modulator@v1.0.0",
    "git:github.com/PathGuided/modulator@836c4d4c",
    "https://github.com/PathGuided/modulator",
  ]) {
    assert.equal(isPinned(unpinned), false, `unpinned source must be rejected: ${unpinned}`);
  }
});

test("blackhole has a worker model without session fallback and is exported", async () => {
  const config = JSON.parse(await readFile(join(root, "config/pi/pi-blackhole/pi-blackhole-config.json"), "utf8"));
  assert.equal(typeof config.model?.provider, "string");
  assert.ok(config.model.provider.length > 0);
  assert.equal(typeof config.model?.id, "string");
  assert.ok(config.model.id.length > 0);
  assert.equal(config.sessionFallback, false);
  const exportScript = await readFile(join(root, "scripts/export-workflow.sh"), "utf8");
  assert.match(exportScript, /config\/pi\/pi-blackhole\/pi-blackhole-config\.json/);
});

test("pi-fff config is tracked, valid, and exported", async () => {
  const config = JSON.parse(await readFile(join(root, "config/pi/pi-fff.json"), "utf8"));
  assert.equal(typeof config, "object");
  assert.ok(config !== null && !Array.isArray(config));
  const gitignore = await readFile(join(root, "config/pi/.gitignore"), "utf8");
  assert.match(gitignore, /^!pi-fff\.json$/m);
  const exportScript = await readFile(join(root, "scripts/export-workflow.sh"), "utf8");
  assert.match(exportScript, /config\/pi\/pi-fff\.json/);
});

test("settings omits runtime deviceId and export-workflow ships themes", async () => {
  const settings = JSON.parse(await readFile(join(root, "config/pi/settings.json"), "utf8"));
  assert.equal("deviceId" in settings, false, "runtime deviceId must not be committed");
  assert.equal(settings.theme, "wana");
  const exportScript = await readFile(join(root, "scripts/export-workflow.sh"), "utf8");
  assert.match(exportScript, /config\/pi\/themes/);
});

test("review loop and prompt template respect the same scope boundary", async () => {
  const settings = await readFile(join(root, "config/pi/extensions/review-loop/settings.ts"), "utf8");
  const template = await readFile(join(root, "config/pi/prompts/double-check.md"), "utf8");
  const fallback = settings.match(/export const DEFAULT_REVIEW_PROMPT = `([\s\S]*?)`;/)?.[1];
  const body = template.replace(/^---\n[\s\S]*?\n---\n/, "").replace(/\n\n\$@\s*$/, "");
  assert.ok(fallback);
  assert.equal(fallback, body);
  assert.match(fallback, /Report pre-existing issues outside the approved scope/);
  assert.match(fallback, /fix those within the approved scope/);
});

test("local goal-loop and tasklist contracts remain present", async () => {
  const goal = await readFile(join(root, "config/pi/extensions/goal-loop.ts"), "utf8");
  const tasklist = await readFile(join(root, "config/pi/extensions/tasklist.ts"), "utf8");
  assert.match(goal, /Symbol\.for\("pi-goal-loop\.active"\)/);
  assert.match(goal, /Symbol\.for\("pi-goal-loop\.goal"\)/);
  assert.match(goal, /pi\.appendEntry\("goal"/);
  assert.match(tasklist, /name: "todo"/);
  assert.match(tasklist, /details: \{ todos \}/);
});

test("side call usage records the returned model and usage", () => {
  const records = [];
  const sink = { appendUsage: (record) => records.push(record) };
  const usage = { input: 100, output: 20, cost: { total: 0.01 } };
  recordSideCallUsage(sink, "heads-up", { provider: "opencode-go", model: "worker", usage }, { provider: "fallback", id: "fallback" }, "second look");
  assert.deepEqual(records, [{ kind: "heads-up", provider: "opencode-go", model: "worker", usage, note: "second look" }]);
});

test("side call usage falls back to the active model and ignores missing or failing accounting", () => {
  const records = [];
  const sink = { appendUsage: (record) => records.push(record) };
  const usage = { input: 10 };
  recordSideCallUsage(sink, "away", { usage }, { provider: "opencode-go", id: "active" });
  recordSideCallUsage(sink, "next-prompt", { provider: "opencode-go", model: "active" }, { provider: "opencode-go", id: "active" });
  recordSideCallUsage({ appendUsage: () => { throw new Error("storage failed"); } }, "goal-loop", { usage }, { provider: "opencode-go", id: "active" });
  recordSideCallUsage({}, "next-prompt", { usage }, { provider: "opencode-go", id: "active" });
  assert.deepEqual(records, [{ kind: "away", provider: "opencode-go", model: "active", usage }]);
});

test("all local side-call extensions append their usage", async () => {
  for (const [file, kind] of [
    ["heads-up.ts", "heads-up"],
    ["next-prompt.ts", "next-prompt"],
    ["away.ts", "away"],
    ["goal-loop.ts", "goal-loop"],
  ]) {
    const source = await readFile(join(root, "config/pi/extensions", file), "utf8");
    assert.match(source, new RegExp(`recordSideCallUsage\\(pi, "${kind}"`), file);
  }
});

test("widget ordering re-applies lower lines when a higher line changes", () => {
  const calls = [];
  const ui = { setWidget: (key, widget) => calls.push([key, Boolean(widget)]) };
  const w = () => ({});
  setWidgetInOrder(ui, "tasklist", w);
  setWidgetInOrder(ui, "goal", w);
  assert.deepEqual(calls.slice(-2), [["goal", true], ["tasklist", true]]);
  calls.length = 0;
  setWidgetInOrder(ui, "goal", undefined);
  assert.deepEqual(calls, [["goal", false], ["tasklist", true]]);
});

test("analytics storage format round-trips a settled run and aggregates correctly", async () => {
  const run = {
    id: "run-1",
    startedAtMs: 1000,
    finishedAtMs: 2000,
    durationMs: 1000,
    triggerSource: "interactive",
    initialProvider: "opencode-go",
    initialModel: "deepseek-v4.1-flash",
    outcome: "success",
    attemptCount: 1,
    generations: [{
      id: "g1", ordinal: 0, provider: "opencode-go", model: "deepseek-v4.1-flash",
      startedAtMs: 1000, finishedAtMs: 1500, durationMs: 500, outcome: "stop", responses: [{ ordinal: 0, occurredAtMs: 1000, status: 200 }],
    }],
    tools: [{
      id: "t1", ordinal: 0, name: "read", provider: "opencode-go", model: "deepseek-v4.1-flash",
      startedAtMs: 1500, finishedAtMs: 1600, durationMs: 100, isError: false, completionState: "finished",
    }],
    skills: [{ id: "s1", name: "verify", initiatedBy: "user", occurredAtMs: 1200, provider: "opencode-go", model: "deepseek-v4.1-flash" }],
    providerErrors: [],
    toolErrorCount: 0,
    providerErrorCount: 0,
    recoveredErrorCount: 0,
  };
  const decoded = decodeStoredRun(encodeStoredRun(run));
  const snapshot = await querySnapshot([decoded], resolveTimeRange("7d", 5000));
  assert.equal(snapshot.overview.responseCycles, 1);
  assert.equal(snapshot.overview.toolCalls, 1);
  assert.equal(snapshot.overview.skillActivations, 1);
  assert.equal(snapshot.tools[0].name, "read");
  assert.equal(snapshot.skills[0].name, "verify");
});

import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";

import { sanitizeTerminal, summarizeResult, toolCallSummary, isCompactTool } from "../config/pi/extensions/ui/tool-summary.ts";
import { redactMessages, redactSecrets } from "../config/pi/extensions/lib/redact.ts";
import { classifyDestructive } from "../config/pi/extensions/lib/destructive.ts";
import { deriveParentSessionFile, deriveSubagentSessionsDir, listSubagentSessionFiles } from "../config/pi/extensions/session-tools/parent-session.ts";
import { deriveSessionsRoot, readSessionHeader } from "../config/pi/extensions/session-tools/session-file.ts";

test("compact tool summaries keep failed writes visible and do not replace them with content", () => {
  const summary = summarizeResult("write", { content: [{ type: "text", text: "EACCES: permission denied" }] }, {
    args: { file_path: "src/app.ts", content: "+not shown on error" },
    isError: true,
  }, false);
  assert.equal(summary.status, "error");
  assert.match(summary.body.map((line) => line.text).join("\n"), /EACCES/);
  assert.doesNotMatch(summary.body.map((line) => line.text).join("\n"), /not shown on error/);
});

test("codemode compact summary retains nested call records", () => {
  const summary = summarizeResult("codemode", {
    content: [{ type: "text", text: "script output" }],
    details: { calls: [
      { name: "read", args: { path: "a.ts" }, status: "ok", durationMs: 4 },
      { name: "bash", args: { command: "false" }, status: "error", error: "exit 1" },
    ] },
  }, {}, false);
  assert.match(summary.summary, /2 calls/);
  const body = summary.body.map((line) => line.text).join("\n");
  assert.match(body, /read a\.ts/);
  assert.match(body, /bash false/);
  assert.match(body, /exit 1/);
});

test("terminal output is sanitized before styling", () => {
  assert.equal(sanitizeTerminal("\x1b[31mred\x1b[0m\u0007"), "red");
  assert.equal(isCompactTool("bash"), true);
  assert.equal(isCompactTool("web_search"), false);
  assert.deepEqual(toolCallSummary("edit", { file_path: "a.ts" }), { icon: "✎", label: "Edit", detail: "a.ts" });
});

test("credential masking catches high-confidence secrets without masking ordinary code", () => {
  const result = redactSecrets("key sk-1234567890abcdef12 and password=supersecret1234 token = getToken()");
  assert.match(result.text, /\[redacted\]/);
  assert.match(result.text, /token = getToken\(\)/);
  assert.ok(result.count >= 2);
  assert.equal(redactSecrets(`ghp_${"abcdefghijklmnopqrstuvwxyz0123456789"}`).text, "[redacted]");
});

test("destructive advice is loose and never flags ordinary cleanup", () => {
  assert.equal(classifyDestructive("git status")?.title, undefined);
  assert.equal(classifyDestructive("rm -rf node_modules")?.title, undefined);
  assert.equal(classifyDestructive("git reset --hard HEAD")?.title, "git reset --hard");
  assert.equal(classifyDestructive("rm -rf /")?.title, "recursive delete");
  assert.equal(classifyDestructive("git push --force origin main")?.title, "force push");
  assert.equal(classifyDestructive("rm -rf /tmp/build")?.title, undefined);
});

test("subagent session layout resolves current and legacy paths with bounded reads", () => {
  const root = mkdtempSync(join(tmpdir(), "pi-sessions-test-"));
  try {
    const parentBase = join(root, "parent-session");
    const childDir = join(parentBase, "run-1", "run-0");
    mkdirSync(childDir, { recursive: true });
    const parentFile = `${parentBase}.jsonl`;
    const childFile = join(childDir, "session.jsonl");
    writeFileSync(parentFile, `${JSON.stringify({ type: "session", parentSession: parentFile })}\n`);
    writeFileSync(childFile, `${JSON.stringify({ type: "session", parentSession: parentFile })}\n`);
    assert.equal(deriveParentSessionFile(childFile), parentFile);
    assert.equal(deriveSubagentSessionsDir(parentFile), parentBase);
    assert.deepEqual(listSubagentSessionFiles(parentBase), [childFile]);
    assert.equal(readSessionHeader(childFile)?.parentSession, parentFile);
    assert.equal(deriveSessionsRoot("/tmp/x/.pi/agent/sessions/--repo--/a.jsonl", "/repo"), "/tmp/x/.pi/agent/sessions");
    // Legacy tasks layout remains readable.
    mkdirSync(join(parentBase, "tasks"), { recursive: true });
    const legacy = join(parentBase, "tasks", "old.jsonl");
    writeFileSync(legacy, `${JSON.stringify({ type: "session" })}\n`);
    assert.equal(deriveParentSessionFile(legacy), parentFile);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

test("analytics reads an old-store formatVersion 1 fixture", async () => {
  const now = 1_700_000_000_000;
  const run = {
    id: "old-fixture", startedAtMs: now - 1000, finishedAtMs: now, durationMs: 1000,
    triggerSource: "interactive", initialProvider: "opencode-go", initialModel: "deepseek-v4.1-flash",
    outcome: "success", attemptCount: 1,
    generations: [{ id: "g1", ordinal: 0, provider: "opencode-go", model: "deepseek-v4.1-flash", startedAtMs: now - 1000, finishedAtMs: now, durationMs: 1000, outcome: "stop", responses: [] }],
    tools: [{ id: "t1", ordinal: 0, name: "read", provider: "opencode-go", model: "deepseek-v4.1-flash", startedAtMs: now - 500, finishedAtMs: now - 400, durationMs: 100, isError: false, completionState: "finished" }],
    skills: [], providerErrors: [], toolErrorCount: 0, providerErrorCount: 0, recoveredErrorCount: 0,
  };
  const fixture = `${JSON.stringify({ formatVersion: 1, run })}\n`;
  const decoded = decodeStoredRun(fixture.trim());
  const snapshot = await querySnapshot([decoded], { fromMs: 0, toMs: now + 1000 });
  assert.equal(snapshot.overview.responseCycles, 1);
  assert.equal(snapshot.overview.toolCalls, 1);
});

test("redactMessages masks tool-call arguments and leaves signed thinking untouched", () => {
  const messages = [
    { role: "assistant", content: [
      { type: "thinking", thinking: "secret plan sk-1234567890abcdef12", signature: "sig" },
      { type: "toolCall", id: "c1", name: "bash", arguments: { command: "echo sk-1234567890abcdef12", apiKey: "password=supersecret1234" } },
    ] },
    { role: "user", content: "my key is ghp_" + "abcdefghijklmnopqrstuvwxyz0123456789" },
  ];
  const result = redactMessages(messages);
  assert.ok(result.count >= 2);
  const assistant = result.messages[0];
  assert.equal(assistant.content[0].thinking, "secret plan sk-1234567890abcdef12");
  assert.match(assistant.content[1].arguments.command, /\[redacted\]/);
  assert.match(result.messages[1].content, /\[redacted\]/);
});

test("tool renderer sanitizes dynamic paths and nested call names before styling", () => {
  const call = toolCallSummary("read", { file_path: "\x1b[31mevil\x1b[0m.ts" });
  assert.equal(call.detail.includes("\x1b"), false);
  const summary = summarizeResult("codemode", {
    content: [{ type: "text", text: "ok" }],
    details: { calls: [{ name: "\x1b[31mbash\x1b[0m", args: { command: "echo hi" }, status: "ok" }] },
  }, {}, false);
  assert.equal(summary.body.map((line) => line.text).join("\n").includes("\x1b"), false);
});

test("git clean dry run is not flagged as destructive", () => {
  assert.equal(classifyDestructive("git clean -nd"), undefined);
  assert.equal(classifyDestructive("git clean --dry-run -f"), undefined);
  assert.equal(classifyDestructive("git clean -fd")?.title, "git clean");
});
