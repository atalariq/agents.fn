import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { test } from "node:test";
import router, {
  DEFAULT_CONFIG,
  continuationPhase,
  effectiveThinking,
  loadConfig,
  mergeConfig,
  pendingWidgetLine,
  routeRequest,
  widgetLineForRoute,
} from "../config/pi/extensions/model-router.ts";

const here = dirname(fileURLToPath(import.meta.url));
const configPath = join(here, "../config/pi/extensions/model-router/config.json");
const cfg = mergeConfig(DEFAULT_CONFIG, JSON.parse(await readFile(configPath, "utf8")));

const catalog = new Set([
  "openai/gpt-6.2-sol",
  "openai/gpt-6.2-astra",
  "openai/gpt-6.3-astra",
  "openai/gpt-6.1-terra",
  "opencode-go/deepseek-v4.1-flash",
  "opencode-go/muse-ember-1.1",
]);

function ctx({ unauthenticated = new Set(), branch = [], classifier = undefined } = {}) {
  return {
    modelRegistry: {
      find: (provider, id) => {
        if (!catalog.has(`${provider}/${id}`)) return undefined;
        return { provider, id, api: "openai-completions" };
      },
      hasConfiguredAuth: (model) => !unauthenticated.has(`${model.provider}/${model.id}`),
      ...(classifier ? classifier : {}),
    },
    sessionManager: { getBranch: () => branch },
  };
}

const user = (text) => ({ role: "user", content: text, timestamp: 1 });
const tool = (toolName, isError = false, details) => ({
  role: "toolResult",
  toolName,
  content: [],
  details,
  isError,
  timestamp: 2,
});
const previous = (provider, id, thinking) => ({
  model: { provider, id, api: "openai-completions" },
  thinkingLevel: thinking,
});
const request = (options) => ({
  model: { provider: "router", id: "auto", api: "pi-virtual" },
  thinkingLevel: "max",
  reason: "user",
  messages: [],
  ...options,
});

async function route(options, context = ctx(), config = cfg, profile = "auto", api = undefined) {
  return routeRequest(request(options), context, config, profile, api);
}

test("planning prompt uses muse-ember:high in the 1M auto lane", async () => {
  const result = await route({ messages: [user("plan the refactor of the router module")] });
  assert.equal(result.model.id, "muse-ember-1.1");
  assert.equal(result.thinkingLevel, "high");
  assert.deepEqual(result.state, { phase: "planning" });
});

test("continuation keeps the previous physical model and thinking", async () => {
  const result = await route({
    reason: "continuation",
    state: { phase: "planning" },
    previous: previous("opencode-go", "muse-ember-1.1", "xhigh"),
    messages: [user("plan X"), tool("bash")],
  });
  assert.equal(result.model.id, "muse-ember-1.1");
  assert.equal(result.thinkingLevel, "xhigh");
  assert.equal(result.state, undefined);
});

test("first successful edit in planning switches continuation to implement once", async () => {
  const result = await route({
    reason: "continuation",
    state: { phase: "planning" },
    previous: previous("opencode-go", "muse-ember-1.1", "xhigh"),
    messages: [user("plan X"), tool("edit")],
  });
  assert.equal(result.model.id, "deepseek-v4.1-flash");
  assert.equal(result.thinkingLevel, "high");
  assert.deepEqual(result.state, { phase: "implementation" });
});

test("failed edit does not switch out of planning", async () => {
  const result = await route({
    reason: "continuation",
    state: { phase: "planning" },
    previous: previous("opencode-go", "muse-ember-1.1", "xhigh"),
    messages: [user("plan X"), tool("edit", true)],
  });
  assert.equal(result.model.id, "muse-ember-1.1");
  assert.equal(result.thinkingLevel, "xhigh");
});

test("retry stays pinned to the failed dispatch even after an edit", async () => {
  const failed = { ...previous("opencode-go", "muse-ember-1.1", "xhigh"), message: { stopReason: "error" } };
  const result = await route({
    reason: "retry",
    state: { phase: "planning" },
    failed,
    messages: [user("plan X"), tool("edit")],
  });
  assert.equal(result.model.id, "muse-ember-1.1");
  assert.equal(result.thinkingLevel, "xhigh");
});

test("approval after planning switches to implementation", async () => {
  const result = await route({ state: { phase: "planning" }, messages: [user("ok, go ahead")] });
  assert.equal(result.model.id, "deepseek-v4.1-flash");
  assert.deepEqual(result.state, { phase: "implementation" });
});

test("short question takes quick with low thinking", async () => {
  const result = await route({ messages: [user("what does this function do?")] });
  assert.equal(result.model.id, "deepseek-v4.1-flash");
  assert.equal(result.thinkingLevel, "low");
  assert.equal(result.state.phase, "quick");
});

test("short action prompt defaults to implementation", async () => {
  const result = await route({ messages: [user("fix the login bug")] });
  assert.equal(result.state.phase, "implementation");
  assert.equal(result.thinkingLevel, "high");
});

test("active pi-goal-loop goal forces implementation", async () => {
  const goalBranch = [{ type: "custom", customType: "goal", data: { condition: "ship it" } }];
  const result = await route({ messages: [user("continue")] }, ctx({ branch: goalBranch }));
  assert.equal(result.state.phase, "implementation");
  const cleared = await route(
    { messages: [user("continue")] },
    ctx({ branch: [{ type: "custom", customType: "goal", data: null }] }),
  );
  assert.notEqual(cleared.state?.phase, "planning");
});

test("goal switch also applies to a continuation", async () => {
  const goalBranch = [{ type: "custom", customType: "goal", data: { condition: "ship it" } }];
  const result = await route(
    {
      reason: "continuation",
      state: { phase: "planning" },
      previous: previous("opencode-go", "muse-ember-1.1", "xhigh"),
      messages: [user("plan X"), tool("bash")],
    },
    ctx({ branch: goalBranch }),
  );
  assert.equal(result.model.id, "deepseek-v4.1-flash");
  assert.deepEqual(result.state, { phase: "implementation" });
});

test("intercom custom-message wake switches continuation to implementation", async () => {
  const intercomBranch = [
    { type: "message", message: { role: "user", content: "working" } },
    { type: "custom_message", customType: "intercom_message", content: "**From peer**", display: true },
  ];
  const result = await route(
    {
      reason: "continuation",
      state: { phase: "planning" },
      previous: previous("opencode-go", "muse-ember-1.1", "xhigh"),
      messages: [user("plan X")],
    },
    ctx({ branch: intercomBranch }),
  );
  assert.equal(result.model.id, "deepseek-v4.1-flash");
  assert.equal(result.state.phase, "implementation");
});

test("open todo list keeps non-planning continuation in implementation", async () => {
  const todoBranch = [
    {
      type: "message",
      message: { role: "toolResult", toolName: "todo", isError: false, details: { todos: [{ content: "x", status: "pending" }] } },
    },
  ];
  const result = await route(
    {
      reason: "continuation",
      state: { phase: "quick" },
      previous: previous("opencode-go", "muse-ember-1.1", "medium"),
      messages: [user("what next?")],
    },
    ctx({ branch: todoBranch }),
  );
  assert.equal(result.model.id, "deepseek-v4.1-flash");
  assert.equal(result.thinkingLevel, "high");
  assert.equal(result.state.phase, "implementation");
  assert.equal(continuationPhase([], ctx({ branch: todoBranch }), { phase: "planning" }), undefined);
});

test("intercom wake prompt on a user turn stays on implementation", async () => {
  const result = await route({ messages: [user("New intercom message above.")] });
  assert.equal(result.state.phase, "implementation");
  assert.equal(result.thinkingLevel, "high");
});

test("selected thinking level is a ceiling per tier", async () => {
  const low = await route({ thinkingLevel: "low", messages: [user("design the architecture")] });
  assert.equal(low.model.id, "muse-ember-1.1");
  assert.equal(low.thinkingLevel, "low");
  const medium = await route({ thinkingLevel: "medium", messages: [user("design the architecture")] });
  assert.equal(medium.model.id, "muse-ember-1.1");
  assert.equal(medium.thinkingLevel, "medium");
  assert.equal(effectiveThinking("high", "max"), "high");
});

test("direct requests follow routes.direct without state", async () => {
  const custom = mergeConfig(DEFAULT_CONFIG, {
    routes: { direct: "plan" },
  });
  const result = await route({ reason: "direct" }, ctx(), custom);
  assert.equal(result.model.id, "muse-ember-1.1");
  assert.equal(result.thinkingLevel, "high");
  assert.equal(result.state, undefined);
  const defaultRoute = await route({ reason: "direct" });
  assert.equal(defaultRoute.model.id, "deepseek-v4.1-flash");
  assert.equal(defaultRoute.thinkingLevel, "low");
});

test("long single-block prompt plans, long pasted dump does not", async () => {
  const brief = await route({ messages: [user("x".repeat(260))] });
  assert.equal(brief.state.phase, "planning");
  assert.equal(brief.model.id, "muse-ember-1.1");
  assert.equal(brief.thinkingLevel, "high");
  const dumpText = Array.from({ length: 14 }, (_, i) => `line ${i} ${"x".repeat(30)}`).join("\n");
  const dump = await route({ messages: [user(dumpText)] });
  assert.equal(dump.state.phase, "implementation");
});

test("fallback follows the auto tier chains", async () => {
  const museDown = new Set(["opencode-go/muse-ember-1.1"]);
  const plan = await route({ messages: [user("design the architecture")] }, ctx({ unauthenticated: museDown }));
  assert.equal(plan.model.id, "deepseek-v4.1-flash");
  assert.equal(plan.thinkingLevel, "high");

  const review = await route({ messages: [user("review the diff")] }, ctx());
  assert.equal(review.model.id, "muse-ember-1.1");
  assert.equal(review.thinkingLevel, "high");
  const reviewDeep = await route({ messages: [user("review the diff")] }, ctx({ unauthenticated: museDown }));
  assert.equal(reviewDeep.model.id, "deepseek-v4.1-flash");
  assert.equal(reviewDeep.thinkingLevel, "max");

  const quick = await route({ messages: [user("what is this?")] }, ctx());
  assert.equal(quick.model.id, "deepseek-v4.1-flash");
  assert.equal(quick.thinkingLevel, "low");

  const deepseekDown = new Set(["opencode-go/deepseek-v4.1-flash"]);
  await assert.rejects(
    route({ messages: [user("fix the bug")] }, ctx({ unauthenticated: deepseekDown })),
    /no available model/,
  );
  await assert.rejects(
    route({ messages: [user("design the architecture")] }, ctx({ unauthenticated: new Set([...museDown, ...deepseekDown]) })),
    /no available model/,
  );
});

test("heavy prompts use deepseek:max without a fallback", async () => {
  const heavy = await route({ messages: [user("edit the agent skill SKILL.md and agent rules")] });
  assert.equal(heavy.state.phase, "heavy");
  assert.equal(heavy.model.id, "deepseek-v4.1-flash");
  assert.equal(heavy.thinkingLevel, "max");
  const deepseekDown = new Set(["opencode-go/deepseek-v4.1-flash"]);
  await assert.rejects(
    route({ messages: [user("rotate the security credentials")] }, ctx({ unauthenticated: deepseekDown })),
    /no available model/,
  );
  const capped = await route({ thinkingLevel: "medium", messages: [user("update the agent skills policy")] });
  assert.equal(capped.model.id, "deepseek-v4.1-flash");
  assert.equal(capped.thinkingLevel, "medium");
});

test("profile presets route with their own tier tables", async () => {
  const autoPlan = await route({ messages: [user("design the architecture")] }, ctx(), cfg, "auto");
  assert.equal(autoPlan.model.id, "muse-ember-1.1");
  assert.equal(autoPlan.thinkingLevel, "high");
  const autoQuick = await route({ messages: [user("what is this?")] }, ctx(), cfg, "auto");
  assert.equal(autoQuick.model.id, "deepseek-v4.1-flash");
  assert.equal(autoQuick.thinkingLevel, "low");
  const autoHeavy = await route({ messages: [user("update the agent skills policy")] }, ctx(), cfg, "auto");
  assert.equal(autoHeavy.model.id, "deepseek-v4.1-flash");
  assert.equal(autoHeavy.thinkingLevel, "max");
  const openaiPlan = await route({ messages: [user("design the architecture")] }, ctx(), cfg, "openai");
  assert.equal(openaiPlan.model.id, "gpt-6.1-terra");
  assert.equal(openaiPlan.thinkingLevel, "high");
  const openaiImplement = await route({ messages: [user("fix the bug")] }, ctx(), cfg, "openai");
  assert.equal(openaiImplement.model.id, "gpt-6.1-terra");
  assert.equal(openaiImplement.thinkingLevel, "medium");
  const openaiReview = await route({ messages: [user("review the diff")] }, ctx(), cfg, "openai");
  assert.equal(openaiReview.model.id, "gpt-6.1-terra");
  assert.equal(openaiReview.thinkingLevel, "high");
  const openaiHeavy = await route({ messages: [user("update the agent skills policy")] }, ctx(), cfg, "openai");
  assert.equal(openaiHeavy.model.id, "gpt-6.1-terra");
  assert.equal(openaiHeavy.thinkingLevel, "high");
});

test("classifier picks the phase when a classifier model is available and records usage", async () => {
  const usage = [];
  const classifierRegistry = {
    findOfType: (type, provider, id) =>
      type === "classifier" && provider === "opencode-go" && id === "jev-1.14"
        ? { provider, id, api: "pi-decisions" }
        : undefined,
    getAvailableOfType: async () => [],
    classify: async () => ({
      stopReason: "stop",
      provider: "opencode-go",
      model: "jev-1.14",
      usage: { input: 10, output: 1, totalTokens: 11, cost: { total: 0 } },
      answers: { phase: { type: "choice", choice: "planning", probabilities: { planning: 0.9 }, confidence: 0.9 } },
    }),
  };
  const context = ctx({ classifier: classifierRegistry });
  const result = await route(
    { messages: [user("fix the login bug")] },
    context,
    cfg,
    "auto",
    { appendUsage: (record) => usage.push(record) },
  );
  assert.equal(result.state.phase, "planning");
  assert.equal(result.model.id, "muse-ember-1.1");
  assert.equal(result.thinkingLevel, "high");
  assert.equal(usage.length, 1);
  assert.equal(usage[0].kind, "router-classifier");
  assert.equal(usage[0].model, "jev-1.14");
});

test("classifier heavy choice routes to the heavy tier", async () => {
  const classifierRegistry = {
    findOfType: (type, provider, id) =>
      type === "classifier" && provider === "opencode-go" && id === "jev-1.14"
        ? { provider, id, api: "pi-decisions" }
        : undefined,
    getAvailableOfType: async () => [],
    classify: async () => ({
      stopReason: "stop",
      provider: "opencode-go",
      model: "jev-1.14",
      answers: { phase: { type: "choice", choice: "heavy", probabilities: { heavy: 0.8 }, confidence: 0.8 } },
    }),
  };
  const result = await route({ messages: [user("touch the release process")] }, ctx({ classifier: classifierRegistry }));
  assert.equal(result.state.phase, "heavy");
  assert.equal(result.model.id, "deepseek-v4.1-flash");
  assert.equal(result.thinkingLevel, "max");
});

test("classifier failure falls back to heuristics", async () => {
  const classifierRegistry = {
    findOfType: (type, provider, id) =>
      type === "classifier" && provider === "opencode-go" && id === "jev-1.14"
        ? { provider, id, api: "pi-decisions" }
        : undefined,
    getAvailableOfType: async () => [],
    classify: async () => {
      throw new Error("network down");
    },
  };
  const result = await route({ messages: [user("fix the login bug")] }, ctx({ classifier: classifierRegistry }));
  assert.equal(result.state.phase, "implementation");
  assert.equal(result.model.id, "deepseek-v4.1-flash");
});

test("classifier disabled uses heuristics", async () => {
  const disabled = mergeConfig(DEFAULT_CONFIG, { classifier: { enabled: false } });
  const result = await route({ messages: [user("what is this?")] }, ctx(), disabled);
  assert.equal(result.state.phase, "quick");
});

test("malformed config overrides fall back to defaults instead of throwing", async () => {
  const merged = mergeConfig(DEFAULT_CONFIG, {
    keywords: { plan: null, review: [3, "audit"], heavy: "nope", approve: "yes" },
    thresholds: { quickMaxChars: "big", planMinChars: -5 },
    routes: { planning: 7 },
    classifier: { enabled: "yes", prefer: "nope", timeoutMs: -1, labels: { planning: "" } },
    profiles: { auto: { tiers: { quick: { chain: [[{ model: "x/y", thinking: "nope" }]] } } } },
  });
  assert.deepEqual(merged.keywords.plan, DEFAULT_CONFIG.keywords.plan);
  assert.deepEqual(merged.keywords.review, ["audit"]);
  assert.deepEqual(merged.keywords.heavy, DEFAULT_CONFIG.keywords.heavy);
  assert.deepEqual(merged.keywords.approve, DEFAULT_CONFIG.keywords.approve);
  assert.equal(merged.thresholds.quickMaxChars, DEFAULT_CONFIG.thresholds.quickMaxChars);
  assert.equal(merged.thresholds.planMinChars, DEFAULT_CONFIG.thresholds.planMinChars);
  assert.equal(merged.routes.planning, DEFAULT_CONFIG.routes.planning);
  assert.equal(merged.classifier.enabled, DEFAULT_CONFIG.classifier.enabled);
  assert.deepEqual(merged.classifier.prefer, DEFAULT_CONFIG.classifier.prefer);
  assert.equal(merged.classifier.timeoutMs, DEFAULT_CONFIG.classifier.timeoutMs);
  // invalid quick tier kept the default chain
  assert.equal(merged.profiles.auto.tiers.quick.chain[0][0].model, "opencode-go/deepseek-v4.1-flash");
  assert.equal(merged.profiles.auto.tiers.quick.chain[0][0].thinking, "low");
  const result = await route({ messages: [user("audit this")] }, ctx(), merged);
  assert.equal(result.state.phase, "review");
});

test("legacy single-candidate tier shape still parses", async () => {
  const merged = mergeConfig(DEFAULT_CONFIG, {
    profiles: { auto: { tiers: { implement: { model: "opencode-go/deepseek-v4.1-flash", thinking: "low" } } } },
  });
  const result = await route({ messages: [user("fix the bug")] }, ctx(), merged);
  assert.equal(result.model.id, "deepseek-v4.1-flash");
  assert.equal(result.thinkingLevel, "low");
});

test("config file loads and registers both profiles", async () => {
  const loaded = loadConfig(configPath);
  assert.equal(loaded.profiles.auto.tiers.plan.chain[0][0].model, "opencode-go/muse-ember-1.1");
  assert.equal(loaded.profiles.auto.tiers.plan.chain[0][0].thinking, "high");
  assert.deepEqual(
    loaded.profiles.auto.tiers.plan.chain.map((group) => group[0].model),
    ["opencode-go/muse-ember-1.1", "opencode-go/deepseek-v4.1-flash"],
  );
  assert.equal(loaded.profiles.auto.tiers.review.chain[0][0].model, "opencode-go/muse-ember-1.1");
  assert.equal(loaded.profiles.auto.tiers.review.chain[0][0].thinking, "high");
  assert.equal(loaded.profiles.auto.tiers.review.chain[1][0].thinking, "max");
  assert.equal(loaded.profiles.auto.tiers.quick.chain[0][0].model, "opencode-go/deepseek-v4.1-flash");
  assert.equal(loaded.profiles.auto.tiers.quick.chain[0][0].thinking, "low");
  assert.equal(loaded.profiles.auto.tiers.implement.chain[0][0].model, "opencode-go/deepseek-v4.1-flash");
  assert.equal(loaded.profiles.auto.tiers.heavy.chain[0][0].model, "opencode-go/deepseek-v4.1-flash");
  assert.equal(loaded.profiles.auto.tiers.heavy.chain[0][0].thinking, "max");
  assert.deepEqual(loaded.classifier.prefer, ["opencode-go/jev-1.14", "typesafe/jev-latest"]);
  assert.equal(loaded.profiles["opencode-go"], undefined);
  assert.equal(loaded.profiles.openai.tiers.quick.chain[0][0].model, "openai/gpt-6.1-terra");
  assert.equal(loaded.profiles.openai.tiers.quick.chain[0][0].thinking, "medium");
  assert.equal(loaded.profiles.openai.tiers.implement.chain[0][0].model, "openai/gpt-6.1-terra");
  assert.equal(loaded.profiles.openai.tiers.implement.chain[0][0].thinking, "medium");
  assert.equal(loaded.profiles.openai.tiers.plan.chain[0][0].model, "openai/gpt-6.1-terra");
  assert.equal(loaded.profiles.openai.tiers.plan.chain[0][0].thinking, "high");
  assert.equal(loaded.profiles.openai.tiers.review.chain[0][0].model, "openai/gpt-6.1-terra");
  assert.equal(loaded.profiles.openai.tiers.heavy.chain[0][0].model, "openai/gpt-6.1-terra");
  assert.equal(loaded.classifier.enabled, true);
  assert.ok(loaded.classifier.labels.heavy.length > 0);
  const registered = [];
  router({ registerVirtualModel: (definition) => registered.push(definition) });
  assert.deepEqual(
    registered.map((definition) => `${definition.provider}/${definition.id}`),
    ["router/auto", "router/openai"],
  );
  assert.deepEqual(registered[0].thinkingLevels, ["low", "medium", "high", "xhigh", "max"]);
  const routed = await registered[0].route(
    request({ messages: [user("plan this")] }),
    ctx(),
  );
  assert.equal(routed.model.id, "muse-ember-1.1");
});

test("default state stays unchanged when the same phase is chosen", async () => {
  const result = await route({
    state: { phase: "implementation" },
    messages: [user("fix another bug")],
  });
  assert.equal(result.model.id, "deepseek-v4.1-flash");
  assert.equal(result.state, undefined);
});

test("widget line names the routed physical model, thinking, and phase", async () => {
  const planned = request({ messages: [user("plan the refactor of the router module")] });
  const plannedRoute = await routeRequest(planned, ctx(), cfg, "auto");
  assert.equal(
    widgetLineForRoute("auto", planned, plannedRoute),
    "router/auto → opencode-go/muse-ember-1.1 · high · planning",
  );

  const sticky = request({
    reason: "continuation",
    state: { phase: "implementation" },
    previous: previous("opencode-go", "muse-ember-1.1", "high"),
    messages: [user("fix X"), tool("bash")],
  });
  const stickyRoute = await routeRequest(sticky, ctx(), cfg, "auto");
  assert.equal(
    widgetLineForRoute("auto", sticky, stickyRoute),
    "router/auto → opencode-go/muse-ember-1.1 · high · implementation",
  );

  const direct = request({ reason: "direct" });
  const directRoute = await routeRequest(direct, ctx(), cfg, "auto");
  assert.match(widgetLineForRoute("auto", direct, directRoute), /· direct$/);
  assert.equal(pendingWidgetLine("openai"), "router/openai → no routed model yet");
});

test("extension paints the widget on route and clears it for a physical model", async () => {
  const registered = [];
  const handlers = {};
  router({
    registerVirtualModel: (definition) => registered.push(definition),
    on: (name, handler) => {
      handlers[name] = handler;
    },
  });
  const painted = [];
  const uiCtx = (model) => ({
    ...ctx(),
    hasUI: true,
    model,
    ui: { setWidget: (key, lines) => painted.push([key, lines]) },
  });

  await handlers.session_start({}, uiCtx({ provider: "router", id: "auto" }));
  assert.deepEqual(painted.at(-1), ["model-router", ["router/auto → no routed model yet"]]);

  const routed = await registered[0].route(
    request({ messages: [user("rotate the security credentials")] }),
    uiCtx({ provider: "router", id: "auto" }),
  );
  assert.equal(routed.model.id, "deepseek-v4.1-flash");
  assert.deepEqual(painted.at(-1), ["model-router", ["router/auto → opencode-go/deepseek-v4.1-flash · max · heavy"]]);

  await handlers.model_select(
    { model: { provider: "openai", id: "gpt-6.2-sol" } },
    uiCtx({ provider: "openai", id: "gpt-6.2-sol" }),
  );
  assert.deepEqual(painted.at(-1), ["model-router", undefined]);

  const brokenCtx = uiCtx({ provider: "router", id: "auto" });
  brokenCtx.ui.setWidget = () => {
    throw new Error("no tui");
  };
  const stillRouted = await registered[0].route(
    request({ messages: [user("fix the login bug")] }),
    brokenCtx,
  );
  assert.equal(stillRouted.model.id, "deepseek-v4.1-flash");
});

test("classifier heavy fails without a fallback when deepseek has no credentials", async () => {
  const classifierRegistry = {
    findOfType: (type, provider, id) =>
      type === "classifier" && provider === "opencode-go" && id === "jev-1.14"
        ? { provider, id, api: "pi-decisions" }
        : undefined,
    getAvailableOfType: async () => [],
    classify: async () => ({
      stopReason: "stop",
      provider: "opencode-go",
      model: "jev-1.14",
      answers: { phase: { type: "choice", choice: "heavy", probabilities: { heavy: 0.9 }, confidence: 0.9 } },
    }),
  };
  const unauthenticated = new Set(["opencode-go/deepseek-v4.1-flash"]);
  await assert.rejects(
    route(
      { messages: [user("touch the release process")] },
      ctx({ classifier: classifierRegistry, unauthenticated }),
    ),
    /no available model/,
  );
});
