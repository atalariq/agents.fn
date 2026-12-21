import assert from "node:assert/strict";
import { test } from "node:test";
import avenContext, {
  isChildSession,
  maybeInjectAvenContext,
  stripPrimer,
} from "../config/pi/extensions/aven-context.ts";

test("stripPrimer returns the live tail from Local Conventions", () => {
  const output = "# Aven CLI Primer\nstatic text\n## Local Conventions\nProject: dotfiles\n## Open Issues\nready=2";
  assert.equal(stripPrimer(output), "## Local Conventions\nProject: dotfiles\n## Open Issues\nready=2");
});

test("stripPrimer skips injection when the marker is absent", () => {
  assert.equal(stripPrimer("# Aven CLI Primer\nNo open issues.\n"), "");
});

test("isChildSession detects PI_SUBAGENT_ID", () => {
  assert.equal(isChildSession({ PI_SUBAGENT_ID: "child-1" }), true);
  assert.equal(isChildSession({ PI_SUBAGENT_ID: "" }), false);
  assert.equal(isChildSession({}), false);
});

function deps(overrides = {}) {
  const sent = [];
  return {
    sent,
    value: {
      env: {},
      runPrime: async () => "# Primer\n## Local Conventions\nProject: agents-fn\n## Open Issues\nready=1",
      branchHasAvenContext: () => false,
      sendCustomMessage: (content) => sent.push(content),
      ...overrides,
    },
  };
}

test("injects the live tail as a passive custom message", async () => {
  const { sent, value } = deps();
  assert.equal(await maybeInjectAvenContext(value), true);
  assert.equal(sent.length, 1);
  assert.match(sent[0], /Aven workspace state/);
  assert.match(sent[0], /Project: agents-fn/);
  assert.doesNotMatch(sent[0], /Aven CLI Primer/);
});

test("skips child sessions and branches that already carry context", async () => {
  const child = deps({ env: { PI_SUBAGENT_ID: "x" } });
  assert.equal(await maybeInjectAvenContext(child.value), false);
  assert.equal(child.sent.length, 0);

  const already = deps({ branchHasAvenContext: () => true });
  assert.equal(await maybeInjectAvenContext(already.value), false);
  assert.equal(already.sent.length, 0);
});

test("skips on a failed or empty primer without throwing", async () => {
  const failing = deps({
    runPrime: async () => {
      throw new Error("aven missing");
    },
  });
  assert.equal(await maybeInjectAvenContext(failing.value), false);
  const empty = deps({ runPrime: async () => "# Primer\nNo open issues.\n" });
  assert.equal(await maybeInjectAvenContext(empty.value), false);
  assert.equal(empty.sent.length, 0);
});

test("registers one session_start handler", () => {
  const hooks = new Map();
  avenContext({
    on: (name, handler) => hooks.set(name, handler),
    sendMessage: () => undefined,
  });
  assert.equal(typeof hooks.get("session_start"), "function");
});
