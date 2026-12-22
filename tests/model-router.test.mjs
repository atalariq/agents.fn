import assert from "node:assert/strict";
import { test } from "node:test";
import router, {
  DEFAULT_CONFIG,
  continuationPhase,
  effectiveThinking,
  mergeConfig,
  pendingWidgetLine,
  routeRequest,
  widgetLineForRoute,
} from "../config/pi/extensions/model-router.ts";

const TEST_MODEL = "opencode-go/test-route-model";
const catalog = new Set([TEST_MODEL]);
const cfg = mergeConfig(DEFAULT_CONFIG, {
  profiles: {
    auto: {
      name: "Test auto",
      tiers: {
        quick: { chain: [[{ model: TEST_MODEL, thinking: "low" }]] },
        plan: { chain: [[{ model: TEST_MODEL, thinking: "high" }]] },
        implement: { chain: [[{ model: TEST_MODEL, thinking: "high" }]] },
        review: { chain: [[{ model: TEST_MODEL, thinking: "max" }]] },
        heavy: { chain: [[{ model: TEST_MODEL, thinking: "max" }]] },
      },
    },
  },
});

function ctx({ unauthenticated = new Set(), branch = [], classifier = undefined, models = {}, contextTokens = undefined } = {}) {
  return {
    modelRegistry: {
      find: (provider, id) => {
        const key = `${provider}/${id}`;
        if (!catalog.has(key) && !(key in models)) return undefined;
        return { provider, id, api: "openai-completions", ...(models[key] ?? {}) };
      },
      hasConfiguredAuth: (model) => !unauthenticated.has(`${model.provider}/${model.id}`),
      ...(classifier ? classifier : {}),
    },
    getContextUsage: () => contextTokens === undefined ? undefined : { tokens: contextTokens },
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
const previous = (provider, id, thinking, model = {}) => ({
  model: { provider, id, api: "openai-completions", ...model },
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

test("planning prompt uses the configured plan tier", async () => {
  const result = await route({ messages: [user("plan the refactor of the router module")] });
  assert.equal(result.model.id, "test-route-model");
  assert.equal(result.thinkingLevel, "high");
  assert.deepEqual(result.state, { phase: "planning" });
});

test("continuation keeps the previous physical model and thinking", async () => {
  const result = await route({
    reason: "continuation",
    state: { phase: "planning" },
    previous: previous("opencode-go", "test-route-model", "xhigh"),
    messages: [user("plan X"), tool("bash")],
  });
  assert.equal(result.model.id, "test-route-model");
  assert.equal(result.thinkingLevel, "xhigh");
  assert.equal(result.state, undefined);
});

test("first successful edit in planning switches continuation to implement once", async () => {
  const result = await route({
    reason: "continuation",
    state: { phase: "planning" },
    previous: previous("opencode-go", "test-route-model", "xhigh"),
    messages: [user("plan X"), tool("edit")],
  });
  assert.equal(result.model.id, "test-route-model");
  assert.equal(result.thinkingLevel, "high");
  assert.deepEqual(result.state, { phase: "implementation" });
});

test("failed edit does not switch out of planning", async () => {
  const result = await route({
    reason: "continuation",
    state: { phase: "planning" },
    previous: previous("opencode-go", "test-route-model", "xhigh"),
    messages: [user("plan X"), tool("edit", true)],
  });
  assert.equal(result.model.id, "test-route-model");
  assert.equal(result.thinkingLevel, "xhigh");
});

test("retry stays pinned to the failed dispatch even after an edit", async () => {
  const failed = { ...previous("opencode-go", "test-route-model", "xhigh"), message: { stopReason: "error" } };
  const result = await route({
    reason: "retry",
    state: { phase: "planning" },
    failed,
    messages: [user("plan X"), tool("edit")],
  });
  assert.equal(result.model.id, "test-route-model");
  assert.equal(result.thinkingLevel, "xhigh");
});

test("approval after planning switches to implementation", async () => {
  const result = await route({ state: { phase: "planning" }, messages: [user("ok, go ahead")] });
  assert.equal(result.model.id, "test-route-model");
  assert.deepEqual(result.state, { phase: "implementation" });
});

test("short question takes quick with low thinking", async () => {
  const result = await route({ messages: [user("what does this function do?")] });
  assert.equal(result.model.id, "test-route-model");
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
      previous: previous("opencode-go", "test-route-model", "xhigh"),
      messages: [user("plan X"), tool("bash")],
    },
    ctx({ branch: goalBranch }),
  );
  assert.equal(result.model.id, "test-route-model");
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
      previous: previous("opencode-go", "test-route-model", "xhigh"),
      messages: [user("plan X")],
    },
    ctx({ branch: intercomBranch }),
  );
  assert.equal(result.model.id, "test-route-model");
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
      previous: previous("opencode-go", "test-route-model", "medium"),
      messages: [user("what next?")],
    },
    ctx({ branch: todoBranch }),
  );
  assert.equal(result.model.id, "test-route-model");
  assert.equal(result.thinkingLevel, "high");
  assert.equal(result.state.phase, "implementation");
  assert.equal(continuationPhase([], ctx({ branch: todoBranch }), { phase: "planning" }), undefined);
});

test("intercom and xmsg wake prompts on a user turn stay on implementation", async () => {
  const legacy = await route({ messages: [user("New intercom message above.")] });
  assert.equal(legacy.state.phase, "implementation");
  assert.equal(legacy.thinkingLevel, "high");

  const xmsg = await route({
    messages: [user('[xmsg] from="agy · id@node" ref=id@node message_id=01TEST\n\nping')],
  });
  assert.equal(xmsg.state.phase, "implementation");
  assert.equal(xmsg.thinkingLevel, "high");
});

test("selected thinking level is a ceiling per tier", async () => {
  const low = await route({ thinkingLevel: "low", messages: [user("design the architecture")] });
  assert.equal(low.model.id, "test-route-model");
  assert.equal(low.thinkingLevel, "low");
  const medium = await route({ thinkingLevel: "medium", messages: [user("design the architecture")] });
  assert.equal(medium.model.id, "test-route-model");
  assert.equal(medium.thinkingLevel, "medium");
  assert.equal(effectiveThinking("high", "max"), "high");
});

test("direct requests follow routes.direct without state", async () => {
  const custom = mergeConfig(cfg, {
    routes: { direct: "plan" },
  });
  const result = await route({ reason: "direct" }, ctx(), custom);
  assert.equal(result.model.id, "test-route-model");
  assert.equal(result.thinkingLevel, "high");
  assert.equal(result.state, undefined);
  const defaultRoute = await route({ reason: "direct" });
  assert.equal(defaultRoute.model.id, "test-route-model");
  assert.equal(defaultRoute.thinkingLevel, "low");
});

test("long single-block prompt plans, long pasted dump does not", async () => {
  const brief = await route({ messages: [user("x".repeat(260))] });
  assert.equal(brief.state.phase, "planning");
  assert.equal(brief.model.id, "test-route-model");
  assert.equal(brief.thinkingLevel, "high");
  const dumpText = Array.from({ length: 14 }, (_, i) => `line ${i} ${"x".repeat(30)}`).join("\n");
  const dump = await route({ messages: [user(dumpText)] });
  assert.equal(dump.state.phase, "implementation");
});

test("auto tiers fall through only to an available candidate", async () => {
  const plan = await route({ messages: [user("design the architecture")] });
  assert.equal(plan.model.id, "test-route-model");
  assert.equal(plan.thinkingLevel, "high");

  const review = await route({ messages: [user("review the diff")] });
  assert.equal(review.model.id, "test-route-model");
  assert.equal(review.thinkingLevel, "max");

  const quick = await route({ messages: [user("what is this?")] });
  assert.equal(quick.model.id, "test-route-model");
  assert.equal(quick.thinkingLevel, "low");

  const unavailable = new Set(["opencode-go/test-route-model"]);
  await assert.rejects(
    route({ messages: [user("fix the bug")] }, ctx({ unauthenticated: unavailable })),
    /no available model/,
  );
  await assert.rejects(
    route({ messages: [user("design the architecture")] }, ctx({ unauthenticated: unavailable })),
    /no available model/,
  );
  await assert.rejects(
    route({ messages: [user("review the diff")] }, ctx({ unauthenticated: unavailable })),
    /no available model/,
  );
});

test("heavy prompts use the heavy tier without a fallback", async () => {
  const heavy = await route({ messages: [user("edit the agent skill SKILL.md and agent rules")] });
  assert.equal(heavy.state.phase, "heavy");
  assert.equal(heavy.model.id, "test-route-model");
  assert.equal(heavy.thinkingLevel, "max");
  const unavailable = new Set(["opencode-go/test-route-model"]);
  await assert.rejects(
    route({ messages: [user("rotate the security credentials")] }, ctx({ unauthenticated: unavailable })),
    /no available model/,
  );
  const capped = await route({ thinkingLevel: "medium", messages: [user("update the agent skills policy")] });
  assert.equal(capped.model.id, "test-route-model");
  assert.equal(capped.thinkingLevel, "medium");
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
  assert.equal(result.model.id, "test-route-model");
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
  assert.equal(result.model.id, "test-route-model");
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
  assert.equal(result.model.id, "test-route-model");
});

test("classifier disabled uses heuristics", async () => {
  const disabled = mergeConfig(cfg, { classifier: { enabled: false } });
  const result = await route({ messages: [user("what is this?")] }, ctx(), disabled);
  assert.equal(result.state.phase, "quick");
});

test("malformed config overrides fall back to defaults instead of throwing", async () => {
  const merged = mergeConfig(cfg, {
    keywords: { plan: null, review: [3, "audit"], heavy: "nope", approve: "yes" },
    thresholds: { quickMaxChars: "big", planMinChars: -5 },
    routes: { planning: 7 },
    classifier: { enabled: "yes", prefer: "nope", timeoutMs: -1, labels: { planning: "" } },
    profiles: { auto: { tiers: { quick: { chain: [[{ model: "x/y", thinking: "nope" }]] } } } },
  });
  assert.deepEqual(merged.keywords.plan, cfg.keywords.plan);
  assert.deepEqual(merged.keywords.review, ["audit"]);
  assert.deepEqual(merged.keywords.heavy, cfg.keywords.heavy);
  assert.deepEqual(merged.keywords.approve, cfg.keywords.approve);
  assert.equal(merged.thresholds.quickMaxChars, cfg.thresholds.quickMaxChars);
  assert.equal(merged.thresholds.planMinChars, cfg.thresholds.planMinChars);
  assert.equal(merged.routes.planning, cfg.routes.planning);
  assert.equal(merged.classifier.enabled, cfg.classifier.enabled);
  assert.deepEqual(merged.classifier.prefer, cfg.classifier.prefer);
  assert.equal(merged.classifier.timeoutMs, cfg.classifier.timeoutMs);
  // invalid quick tier kept the default chain
  assert.equal(merged.profiles.auto.tiers.quick.chain[0][0].model, "opencode-go/test-route-model");
  assert.equal(merged.profiles.auto.tiers.quick.chain[0][0].thinking, "low");
  const result = await route({ messages: [user("audit this")] }, ctx(), merged);
  assert.equal(result.state.phase, "review");
});

test("legacy single-candidate tier shape still parses", async () => {
  const merged = mergeConfig(cfg, {
    profiles: { auto: { tiers: { implement: { model: "opencode-go/test-route-model", thinking: "low" } } } },
  });
  const result = await route({ messages: [user("fix the bug")] }, ctx(), merged);
  assert.equal(result.model.id, "test-route-model");
  assert.equal(result.thinkingLevel, "low");
});

test("default state stays unchanged when the same phase is chosen", async () => {
  const result = await route({
    state: { phase: "implementation" },
    messages: [user("fix another bug")],
  });
  assert.equal(result.model.id, "test-route-model");
  assert.equal(result.state, undefined);
});

test("widget line names the routed physical model, thinking, and phase", async () => {
  const planned = request({ messages: [user("plan the refactor of the router module")] });
  const plannedRoute = await routeRequest(planned, ctx(), cfg, "auto");
  assert.equal(
    widgetLineForRoute("auto", planned, plannedRoute),
    "router/auto → opencode-go/test-route-model · high · planning",
  );

  const sticky = request({
    reason: "continuation",
    state: { phase: "implementation" },
    previous: previous("opencode-go", "test-route-model", "high"),
    messages: [user("fix X"), tool("bash")],
  });
  const stickyRoute = await routeRequest(sticky, ctx(), cfg, "auto");
  assert.equal(
    widgetLineForRoute("auto", sticky, stickyRoute),
    "router/auto → opencode-go/test-route-model · high · implementation",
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
  const autoDefinition = registered.find((definition) => definition.provider === "router" && definition.id === "auto") ?? registered[0];
  assert.ok(autoDefinition);
  const uiCtx = (model) => ({
    ...ctx(),
    modelRegistry: {
      find: (provider, id) => ({ provider, id, api: "openai-completions" }),
      hasConfiguredAuth: () => true,
    },
    hasUI: true,
    model,
    ui: { setWidget: (key, lines) => painted.push([key, lines]) },
  });

  await handlers.session_start({}, uiCtx({ provider: "router", id: autoDefinition.id }));
  assert.deepEqual(painted.at(-1), ["model-router", [`router/${autoDefinition.id} → no routed model yet`]]);

  const routed = await autoDefinition.route(
    request({ messages: [user("rotate the security credentials")] }),
    uiCtx({ provider: "router", id: autoDefinition.id }),
  );
  assert.deepEqual(painted.at(-1), [
    "model-router",
    [`router/${autoDefinition.id} → ${routed.model.provider}/${routed.model.id} · ${routed.thinkingLevel} · heavy`],
  ]);

  await handlers.model_select(
    { model: { provider: "openai", id: "test-physical-model" } },
    uiCtx({ provider: "openai", id: "test-physical-model" }),
  );
  assert.deepEqual(painted.at(-1), ["model-router", undefined]);

  const brokenCtx = uiCtx({ provider: "router", id: autoDefinition.id });
  brokenCtx.ui.setWidget = () => {
    throw new Error("no tui");
  };
  const stillRouted = await autoDefinition.route(
    request({ messages: [user("fix the login bug")] }),
    brokenCtx,
  );
  assert.ok(stillRouted.model.id);
});

test("context pressure skips candidates that do not fit and falls back to a fitting one", async () => {
  const small = "opencode-go/small-window";
  const medium = "opencode-go/medium-window";
  const models = {
    [small]: { contextWindow: 64_000 },
    [medium]: { contextWindow: 128_000 },
    [TEST_MODEL]: { contextWindow: 1_000_000 },
  };
  const config = mergeConfig(cfg, {
    profiles: {
      auto: {
        tiers: {
          implement: {
            chain: [
              [{ model: small, thinking: "low" }],
              [{ model: medium, thinking: "medium" }],
              [{ model: TEST_MODEL, thinking: "high" }],
            ],
          },
        },
      },
    },
  });
  const tight = await route({ messages: [user("fix the bug")] }, ctx({ models, contextTokens: 120_000 }), config);
  assert.equal(tight.model.id, "test-route-model");
  assert.equal(tight.capacity, undefined);
  const roomy = await route({ messages: [user("fix the bug")] }, ctx({ models, contextTokens: 100_000 }), config);
  assert.equal(roomy.model.id, "medium-window");
  assert.equal(roomy.capacity, undefined);
});

test("context pressure reports compact first when no candidate fits and there is no previous model", async () => {
  const small = "opencode-go/small-window";
  const config = mergeConfig(cfg, {
    profiles: { auto: { tiers: { heavy: { chain: [[{ model: small, thinking: "max" }]] } } } },
  });
  const options = { messages: [user("rotate the security credentials")] };
  const result = await route(options, ctx({ models: { [small]: { contextWindow: 64_000 } }, contextTokens: 120_000 }), config);
  assert.equal(result.model.id, "small-window");
  assert.equal(result.capacity, "compact_first");
  assert.match(widgetLineForRoute("auto", request(options), result), /compact first$/);
});

test("context pressure stays on the previous model when no tier candidate fits", async () => {
  const small = "opencode-go/small-window";
  const config = mergeConfig(cfg, {
    profiles: {
      auto: {
        tiers: {
          implement: { chain: [[{ model: small, thinking: "low" }]] },
        },
      },
    },
  });
  const options = {
    reason: "continuation",
    state: { phase: "planning" },
    previous: previous("opencode-go", "test-route-model", "xhigh", { contextWindow: 1_000_000 }),
    messages: [user("plan X"), tool("edit")],
  };
  const context = ctx({
    models: { [small]: { contextWindow: 64_000 }, [TEST_MODEL]: { contextWindow: 1_000_000 } },
    contextTokens: 120_000,
  });
  const result = await route(options, context, config);
  assert.equal(result.model.id, "test-route-model");
  assert.equal(result.thinkingLevel, "xhigh");
  assert.deepEqual(result.state, { phase: "implementation" });
  assert.equal(result.capacity, "stay");
  assert.equal(
    widgetLineForRoute("auto", request(options), result),
    "router/auto → opencode-go/test-route-model · xhigh · implementation · stay (context)",
  );
});

test("classifier heavy fails without a fallback when the tier has no credentials", async () => {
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
  const unauthenticated = new Set(["opencode-go/test-route-model"]);
  await assert.rejects(
    route(
      { messages: [user("touch the release process")] },
      ctx({ classifier: classifierRegistry, unauthenticated }),
    ),
    /no available model/,
  );
});
