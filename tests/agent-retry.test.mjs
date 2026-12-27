import assert from "node:assert/strict";
import { chmodSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { setTimeout as delay } from "node:timers/promises";
import limitHandoff from "../config/pi/extensions/limit-handoff.ts";
import plugin from "../config/opencode/plugins/agent-retry.ts";

function fixture(t) {
  const root = mkdtempSync(join(tmpdir(), "agent-retry-"));
  const oldPath = process.env.PATH;
  const executable = join(root, "agent-retry");
  writeFileSync(executable, "#!/bin/sh\nsleep 0.05\necho resume\n");
  chmodSync(executable, 0o700);
  process.env.PATH = root + ":" + oldPath;
  t.after(() => {
    process.env.PATH = oldPath;
    rmSync(root, { recursive: true, force: true });
  });
  return root;
}

test("Pi resumes once, and skips new work, shutdown and expired goals", async t => {
  const cwd = fixture(t);
  const hooks = {};
  const messages = [];
  const guard = Symbol.for("pi-goal-loop.retry");
  let expired = false;
  globalThis[guard] = () => () => !expired;
  t.after(() => { delete globalThis[guard]; });
  limitHandoff({
    on: (key, callback) => { hooks[key] = callback; },
    registerCommand() {},
    sendUserMessage: message => messages.push(message),
  });
  const ctx = {
    cwd, hasUI: true, model: { provider: "test" },
    isIdle: () => true, hasPendingMessages: () => false,
    sessionManager: { getSessionId: () => "session", getBranch: () => [] },
  };
  function fail(timestamp) {
    hooks.message_end({ message: { role: "assistant", timestamp, stopReason: "error", errorMessage: "usage limit" } });
    hooks.agent_settled({ aborted: false }, ctx);
  }
  fail(1);
  await delay(180);
  assert.deepEqual(messages, ["resume"]);
  fail(2);
  hooks.agent_start();
  fail(3);
  hooks.session_shutdown();
  fail(4);
  expired = true;
  await delay(180);
  assert.deepEqual(messages, ["resume"]);
});

test("OpenCode only prompts a failed root that is still open", async t => {
  fixture(t);
  let prompt;
  let emit;
  const sent = [];
  const dispose = await plugin.setup({
    session: {
      hook: async (_, handler) => { prompt = handler; return { dispose() {} }; },
      get: async ({ sessionID }) => ({ parentID: sessionID === "child" ? "a" : null }),
      prompt: async input => { sent.push(input); },
    },
    event: { async *subscribe({ signal }) {
      while (!signal.aborted) {
        const event = await new Promise(resolve => { emit = resolve; });
        if (event) yield event;
      }
    } },
  });
  for (const sessionID of ["a", "child", "closed"]) {
    await prompt({ sessionID });
    emit({ type: "session.execution.failed", data: { sessionID } });
    await delay(5);
  }
  emit({ type: "session.deleted", data: { sessionID: "closed" } });
  await delay(180);
  const done = dispose();
  emit(null);
  await done;
  assert.deepEqual(sent, [{ sessionID: "a", text: "resume" }]);
});
