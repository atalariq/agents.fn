import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import limitHandoff, {
  buildHandoffMarkdown,
  extractGoalFromBranch,
  extractRecentActivity,
  extractTasksFromBranch,
  isUsageLimitError,
  notifyLivePeer,
  parseHandoverArgs,
  pickLivePeer,
  sanitizeSlug,
  writeLimitHandoff,
} from "../config/pi/extensions/limit-handoff.ts";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..");

test("isUsageLimitError matches provider quota/rate limits and ignores normal errors", () => {
  assert.equal(isUsageLimitError("HTTP 429 Too Many Requests"), true);
  assert.equal(isUsageLimitError("You have hit your usage limit for this plan"), true);
  assert.equal(isUsageLimitError("insufficient_quota: check billing"), true);
  assert.equal(isUsageLimitError("rate_limit_exceeded"), true);
  assert.equal(isUsageLimitError("Weekly limit reached"), true);

  assert.equal(isUsageLimitError("ECONNRESET"), false);
  assert.equal(isUsageLimitError("context_length_exceeded"), false);
  assert.equal(isUsageLimitError("Request was aborted"), false);
  assert.equal(isUsageLimitError(""), false);
  assert.equal(isUsageLimitError(undefined), false);
});

test("sanitizeSlug and parseHandoverArgs handle slugs and flags safely", () => {
  assert.equal(sanitizeSlug("Fix Auth / 123!"), "fix-auth-123");
  assert.equal(sanitizeSlug("   ", "auto-limit"), "auto-limit");
  assert.deepEqual(parseHandoverArgs("my-task --to agy"), { slug: "my-task", target: "agy", notifyXmsg: true });
  assert.deepEqual(parseHandoverArgs("--no-xmsg quick"), { slug: "quick", target: undefined, notifyXmsg: false });
  assert.deepEqual(parseHandoverArgs("--to=claude-1"), { slug: undefined, target: "claude-1", notifyXmsg: true });
});

test("branch extractors recover goal, tasks, and redacted recent prompts/tools", () => {
  const fakeSecret = ["sk", "1234567890abcdefghijklmnop"].join("-");
  const branch = [
    { type: "custom", customType: "goal", data: { goal: "Ship offline runtime test" } },
    {
      type: "message",
      message: {
        role: "user",
        content: `Fix token leak ${fakeSecret} in tests`,
      },
    },
    {
      type: "message",
      message: {
        role: "toolResult",
        toolName: "todo",
        isError: false,
        details: {
          todos: [
            { content: "Write test", status: "completed", result: "pass" },
            { content: "Run public check", status: "in_progress" },
          ],
        },
      },
    },
    {
      type: "message",
      message: { role: "toolResult", toolName: "bash", isError: true },
    },
  ];

  assert.equal(extractGoalFromBranch(branch), "Ship offline runtime test");
  assert.deepEqual(extractTasksFromBranch(branch), [
    { content: "Write test", status: "completed", result: "pass" },
    { content: "Run public check", status: "in_progress" },
  ]);
  const activity = extractRecentActivity(branch);
  assert.equal(activity.recentPrompts.length, 1);
  assert.doesNotMatch(activity.recentPrompts[0], /sk-123456/);
  assert.match(activity.recentPrompts[0], /\[redacted\]/);
  assert.deepEqual(activity.recentTools, ["todo (ok)", "bash (error)"]);

  const cleared = [...branch, { type: "custom", customType: "tasklist", data: { cleared: true } }];
  assert.deepEqual(extractTasksFromBranch(cleared), []);
});

test("pickLivePeer prefers live non-Pi instances in priority order", () => {
  const picked = pickLivePeer([
    { address: "pi-1@host", kind: "instance", harness: "pi", status: "live" },
    { address: "claude-1@host", kind: "instance", harness: "claude", status: "live" },
    { address: "agy-1@host", kind: "instance", harness: "agy", status: "live" },
    { address: "agy-old@host", kind: "instance", harness: "agy", status: "parked" },
  ]);
  assert.equal(picked?.address, "agy-1@host");

  const onlyPi = pickLivePeer([{ address: "pi-1@host", kind: "instance", harness: "pi", status: "live" }]);
  assert.equal(onlyPi, undefined);
});

test("writeLimitHandoff writes portable markdown and auto-pings live xmsg peer", () => {
  const dir = mkdtempSync(join(tmpdir(), "limit-handoff-test-"));
  try {
    const xmsgCalls = [];
    const exec = (file, args) => {
      if (file === "git") {
        if (args[0] === "rev-parse" && args[1] === "--show-toplevel") return dir;
        if (args[0] === "remote") return "git@github.com:example/repo.git";
        if (args[0] === "branch") return "main";
        if (args[0] === "rev-parse" && args[1] === "HEAD") return "abcdef1234567890";
        if (args[0] === "status") return " M src/app.ts";
        if (args[0] === "diff") return " src/app.ts | 2 +-";
      }
      if (file === "xmsg" && args[0] === "list") {
        return JSON.stringify({
          recipients: [
            { address: "pi-self@node", kind: "instance", harness: "pi", status: "live" },
            { address: "agy-peer@node", kind: "instance", harness: "agy", status: "live" },
          ],
        });
      }
      if (file === "xmsg" && args[0] === "send") {
        xmsgCalls.push(args);
        return '{"ok":true}';
      }
      throw new Error(`unexpected exec: ${file} ${args.join(" ")}`);
    };

    const ctx = {
      cwd: dir,
      model: { provider: "router", id: "openai" },
      sessionManager: {
        getSessionId: () => "sess-42",
        getBranch: () => [
          { type: "message", message: { role: "user", content: "Finish the migration" } },
        ],
      },
    };

    const result = writeLimitHandoff(
      ctx,
      { slug: "auto-limit", trigger: "usage-limit", errorMessage: "HTTP 429 usage limit reached", notifyXmsg: true },
      { exec },
    );

    assert.equal(result.relativePath, ".local/handoff/auto-limit.md");
    assert.equal(result.xmsg.sent, true);
    assert.equal(result.xmsg.recipient, "agy-peer@node");
    assert.equal(xmsgCalls.length, 1);
    assert.equal(xmsgCalls[0][1], "agy-peer@node");
    assert.match(xmsgCalls[0][2], /\.local\/handoff\/auto-limit\.md/);

    const content = readFileSync(result.absolutePath, "utf8");
    assert.match(content, /Repository: `git@github\.com:example\/repo\.git`/);
    assert.match(content, /Branch: `main`/);
    assert.match(content, /Trigger: `usage-limit`/);
    assert.match(content, /Finish the migration/);
    assert.match(content, /M src\/app\.ts/);
    assert.doesNotMatch(content, new RegExp(dir.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")));
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("limitHandoff extension auto-writes on settled usage-limit error and exposes /handover", async () => {
  const dir = mkdtempSync(join(tmpdir(), "limit-handoff-ext-"));
  try {
    const events = new Map();
    let command;
    const notices = [];
    const pi = {
      on: (name, handler) => events.set(name, handler),
      registerCommand: (name, spec) => {
        if (name === "handover") command = spec.handler;
      },
    };
    limitHandoff(pi);
    assert.ok(events.has("message_end"));
    assert.ok(events.has("agent_settled"));
    assert.equal(typeof command, "function");

    const ctx = {
      cwd: dir,
      model: { provider: "openai", id: "gpt-6.1-terra" },
      ui: { notify: (msg, level) => notices.push({ msg, level }) },
      sessionManager: {
        getSessionId: () => "sess-ext",
        getBranch: () => [{ type: "message", message: { role: "user", content: "Continue work" } }],
      },
    };

    events.get("message_end")({
      message: { role: "assistant", stopReason: "error", errorMessage: "rate limit exceeded (429)", timestamp: 1001 },
    });
    events.get("agent_settled")({ aborted: false }, ctx);

    const autoFile = join(dir, ".local", "handoff", "auto-limit.md");
    const autoContent = readFileSync(autoFile, "utf8");
    assert.match(autoContent, /usage-limit/);
    assert.equal(notices.length, 1);
    assert.equal(notices[0].level, "warning");

    // Repeated settlement without a new limit error does not rewrite.
    events.get("agent_settled")({ aborted: false }, ctx);
    assert.equal(notices.length, 1);

    await command("custom-slug --no-xmsg", ctx);
    const manualFile = join(dir, ".local", "handoff", "custom-slug.md");
    assert.match(readFileSync(manualFile, "utf8"), /# Handoff: custom-slug/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("notifyLivePeer degrades cleanly when xmsg is disabled or missing", () => {
  const snapshot = {
    slug: "auto-limit",
    trigger: "usage-limit",
    sessionId: "s1",
    modelLabel: "router/openai",
    git: { repoRoot: "/tmp", repository: "repo", branch: "main", revision: "1234567890ab", statusShort: "", diffStat: "" },
    tasks: [],
    recentPrompts: [],
    recentTools: [],
    timestampIso: "2026-12-23T00:00:00.000Z",
  };
  assert.equal(buildHandoffMarkdown(snapshot).includes("Clean working tree."), true);
  assert.deepEqual(notifyLivePeer(".local/handoff/auto-limit.md", snapshot, { enabled: false }), {
    sent: false,
    reason: "xmsg disabled by flag",
  });
  const missing = notifyLivePeer(".local/handoff/auto-limit.md", snapshot, {}, {
    exec: () => {
      throw new Error("ENOENT");
    },
  });
  assert.equal(missing.sent, false);
  assert.equal(missing.reason, "xmsg unavailable");
});

test("scripts/handover.sh resolves auto-limit.md and builds harness resume command in dry-run mode", () => {
  const dir = mkdtempSync(join(tmpdir(), "handover-cli-test-"));
  try {
    mkdirSync(join(dir, ".local", "handoff"), { recursive: true });
    writeFileSync(join(dir, ".local", "handoff", "auto-limit.md"), "# Handoff\n", "utf8");

    const script = join(root, "scripts", "handover.sh");
    const runAgy = spawnSync("bash", [script, "--dry-run", "agy"], { cwd: dir, encoding: "utf8" });
    assert.equal(runAgy.status, 0, runAgy.stderr);
    assert.match(runAgy.stdout, /^agy /);
    assert.match(runAgy.stdout, /\.local\/handoff\/auto-limit\.md/);
    assert.match(runAgy.stdout, /handoff-read/);

    const runClaude = spawnSync("bash", [script, "--dry-run", "claude"], { cwd: dir, encoding: "utf8" });
    assert.equal(runClaude.status, 0, runClaude.stderr);
    assert.match(runClaude.stdout, /^claude /);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
