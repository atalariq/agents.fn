import assert from "node:assert/strict";
import { test } from "node:test";
import { DEFAULT_CONFIG, mergeConfig, routeRequest } from "../config/pi/extensions/model-router.ts";

const TEST_MODEL = "opencode-go/test-route-model";
const tier = { chain: [[{ model: TEST_MODEL, thinking: "high" }]] };
const config = mergeConfig(DEFAULT_CONFIG, {
  profiles: {
    auto: {
      name: "Test auto",
      tiers: { quick: tier, plan: tier, implement: tier, review: tier, heavy: tier },
    },
  },
});
const context = {
  modelRegistry: {
    find: (provider, id) => provider === "opencode-go" && id === "test-route-model" ? { provider, id, api: "openai-completions" } : undefined,
    hasConfiguredAuth: () => true,
  },
  sessionManager: { getBranch: () => [] },
};
const user = (content) => ({ role: "user", content, timestamp: 1 });
const tool = (toolName, isError = false) => ({ role: "toolResult", toolName, isError, content: [], timestamp: 2 });
const route = (params) => routeRequest({
  model: { provider: "router", id: "auto", api: "pi-virtual" },
  thinkingLevel: "max", reason: "user", messages: [], ...params,
}, context, config, "auto");

test("offline routing follows a plan, explicit approval, continuation and review", async () => {
  const plan = await route({ messages: [user("Rancang rencana perubahan konfigurasi; jangan edit dulu.")] });
  assert.equal(plan.state.phase, "planning");
  const approval = await route({ state: plan.state, messages: [user("setuju, lanjut")] });
  assert.equal(approval.state.phase, "implementation");
  const continued = await route({ reason: "continuation", state: approval.state, previous: approval, messages: [user("setuju, lanjut"), tool("edit")] });
  assert.equal(continued.model.id, approval.model.id);
  assert.equal(continued.thinkingLevel, approval.thinkingLevel);
  const review = await route({ state: approval.state, messages: [user("review diff ini")] });
  assert.equal(review.state.phase, "review");
});

test("a failed edit during planning does not switch the continuation", async () => {
  const plan = await route({ messages: [user("Rancang rencana perubahan konfigurasi.")] });
  const result = await route({ reason: "continuation", state: plan.state, previous: plan, messages: [user("Rancang rencana perubahan konfigurasi."), tool("edit", true)] });
  assert.equal(result.state, undefined);
  assert.equal(result.model.id, plan.model.id);
  assert.equal(result.thinkingLevel, plan.thinkingLevel);
});
