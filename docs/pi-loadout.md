# Pi loadout

`config/pi/settings.json` is the tracked starter. On the ThinkPad Hjem links it
to `~/.pi/agent/settings.json`; the standalone `nix run .#pi` profile starts
there and keeps its own writable state under
`${XDG_STATE_HOME:-~/.local/state}/pi/standalone/agent`. Auth, sessions, MCP
auth, project trust, and npm caches stay in the profile that owns them.

## Active packages

| Package | Why it is here |
| --- | --- |
| `pi-lens@4.6.0` | LSP, diagnostics, structural rules, formatters, and type checks. |
| `pi-mcp-adapter@7.0.1` | The only MCP client. Shared `.mcp.json` files work with Claude Code; built-in MCP stays disabled. |
| `pi-web-access@0.48.0` | Web search, source fetching, and evidence collection. |
| `pi-subagents@0.90.0` | Background delegation and worktree isolation for the native Pi roles. |
| `pi-agent-browser-native@0.9.65` | Native browser tool with a shared isolated profile instead of the MCP server. |
| `pi-btw@0.10.1` | `/btw` side conversation in an overlay with its own tool-capable sub-session. |
| `pi-goal-loop@0.2.6` | `/goal` keeps running until a second look confirms the goal; pairs with `pi-tasklist`. |
| `pi-hermes-memory@0.13.0` | Persistent memory, session search, and secret scanning over built-in `node:sqlite`. |
| `pi-intercom@0.19.0` | Session-to-session messaging and `/handover` over a local broker; supplies the `contact_supervisor` bridge. |
| `pi-tasklist@0.2.8` | Task list that survives compaction, shown above the input; reads `pi-goal-loop`'s goal. |
| `pi-warden@2.21.4` | Runtime guardrails: destructive-command floor, secret masking, loop detection. Offline by default; the judge is opt-in. |

`pi-background@0.4.18` is held out until `pi-warden` can inspect `bg_run`:
Warden's `commandOf` only understands its fixed command tools, so `bg_run` would
be an unguarded shell path. Re-add it after Warden covers `bg_run` and a test
proves the same destructive command is blocked through `bash` and `bg_run`.

## Roles and limits

`config/pi/agents/` defines five native Pi roles: `scout`, `researcher`,
`implementer`, `reviewer`, and `tester`. Built-in external worker profiles are
disabled. The Pi main session owns planning and design with the owner.

ThinkPad settings select explicit models and thinking levels per role in
`subagents.agentOverrides`: `scout`, `researcher`, and `tester` run
`opencode-go/deepseek-v4.1-flash` at low, `implementer` the same model at high
(alternative: `opencode-go/muse-ember-1.1-free` at high–max), and `reviewer`
`openai/gpt-6.2-sol` at high. Tester stays on the cheap 1M model because it
executes checks and reports evidence; OpenAI models are reserved for reviewer
and heavy/high-trust work such as creating or editing agent skills. Planning
and implementation default to 1M-context models. The standalone profile removes
those overrides when it seeds settings, so roles inherit the user's selected
session model unless a launch overrides it. A missing model fails the role;
nothing switches providers silently.

`config/pi/extensions/subagent/config.json` starts with at most 3 active
children, 8 spawns per run, and 24 per parent session. Reviewer is the only role
allowed to delegate, and only to researcher. Implementer is the only role that
edits source; tester runs checks and returns evidence; scout, researcher, and
reviewer are read-only.

## Model router

`config/pi/extensions/model-router.ts` registers one virtual model per profile:
`router/auto` (default), `router/opencode-go`, and `router/openai`, built on
Pi's `registerVirtualModel` and the tier idea of `@yeliu84/pi-model-router`.
Its config lives in `config/pi/extensions/model-router/config.json`.

Each profile owns `tiers` keyed by name. A tier is an ordered `chain` of
groups: candidates in one group are interchangeable (`/`), later groups are
fallbacks (`>`). Every candidate carries its own model and thinking level.
The `auto` preset (planning and implementation stay on 1M-context models;
OpenAI is reserved for review and heavy/high-trust work):

- `quick`: muse-ember medium / deepseek-flash low
- `plan`: muse-ember xhigh / deepseek-flash max
- `implement`: muse-ember high / deepseek-flash high
- `review`: gpt-6.2-sol high > muse-ember max / deepseek-flash max > gpt-6.2-astra high
- `heavy`: gpt-6.2-sol high > gpt-6.2-astra high

muse-ember leads each interchangeable group so it is tested first; swap the
entries inside a group to fall back to deepseek-flash. `opencode-go` and
`openai` presets keep the same phase shape on their provider's models (the
`opencode-go` heavy tier stays on deepseek/muse; `openai` heavy uses
sol/astra).

Routing per request:

- A user turn asks a classifier model when one is authenticated
  (`classifier.enabled`, `model: "auto"` tries `opencode-go/jev-1.14`,
  `gpt-6-luna-decision`, `gemini-decision-1`, `openai/gpt-6-luna`, or
  `typesafe/jev-latest`; `provider/model` pins one). Classifier usage is
  recorded as `router-classifier`. When no classifier is available or the call
  fails, keyword/threshold heuristics decide: a heavy/high-trust keyword
  (skills, agent rules, security, credentials, secrets, trust) → heavy; review
  or plan keyword; short question → quick; single-block prompt ≥ 220 chars and
  ≤ 8 lines → planning; otherwise implement. The classifier criteria include a
  `heavy` choice (gpt-6.2-sol with gpt-6.2-astra fallback) for the same kind of
  work, so Jev can route heavy tasks to the heavier models.
- After the first successful `edit`/`write` in planning (the next request), the
  continuation switches to `implement` once (one prompt-cache miss). Retries stay pinned to
  the failed dispatch. Other continuations keep the previous physical model and
  thinking, except that an active `pi-goal-loop` goal or a `pi-intercom`
  `custom_message` wake switches to `implement`, and an open `pi-tasklist` list
  keeps non-planning work in `implement`. `direct` requests follow
  `routes.direct`.
- Thinking is automatic per candidate. The selected virtual thinking level is
  a ceiling (`modelThinkingLevels["router/auto"] = "max"` lets each candidate
  decide).
- A tier walks its groups and picks the first candidate whose model is in the
  catalog, is not virtual, and has configured credentials. The request errors
  only when no candidate in the chain is usable. Unknown or malformed config
  fields fall back to the built-in defaults.

The tracked default stays the physical model `opencode-go/deepseek-v4.1-flash`:
`pi-btw` creates its own child session with the parent's selected model and does
not load the parent's router extension, so a virtual default breaks `/btw`.
Select the router per session with `/model router/auto` (or `router/opencode-go`
/ `router/openai`).

## Tools, context, and caching

`defaultTools` keeps `read`, `bash`, `edit`, `write`, `codemode`,
`tool_search`, and `grep`. CodeGraph is obtained through MCP instead of a
Pi-only wrapper. `pi-lens` supplies LSP and search tools. RTK is a binary plus
the upstream Pi hook in `extensions/rtk.ts`; it only rewrites bash commands and
does not replace `pi-rtk-optimizer`'s read/grep compaction.

Native automatic compaction is enabled. Per-model recent-token budgets remain
in `compaction.modelOverrides`. The local `aven-context` extension injects live
aven workspace state at session start when open issues exist.

## MCP

`config/pi/mcp-adapter.json` is the canonical global adapter config: it declares
`codegraph` and `context7` so `pi-subagents` can resolve their `mcp:` selectors
from the metadata cache. There is no separate `config/pi/mcp.json`; built-in MCP
stays disabled in `settings.json`, so the adapter config is the only global copy.
Per-project servers belong in a project-root `.mcp.json`, shared with Claude
Code:

```json
{
  "mcpServers": {
    "codegraph": {
      "command": "codegraph",
      "args": ["serve", "--mcp"]
    }
  }
}
```

Project servers are not trusted or connected automatically.

## Extension playbooks

- **`pi-goal-loop`** — `/goal all tests pass`, then Pi stops only when a check
  of the conversation verifies the condition; `/goal` shows it, `/goal clear`
  drops it. Limits: `/goal --cost 10 --time 8h <condition>`; pause with Escape
  or three tool-less turns. The check runs on the current model at the current
  thinking level to reuse the prompt cache (with `router/auto` selected it
  routes as a `direct` request → quick tier). Optional settings:
  `"goal": { "checkModel": "provider/model", "maxTurns": 12 }`. See
  `pi-tasklist` for plan items; with the router, an active goal keeps
  continuations in `implement`.
- **`pi-intercom`** — Alt+M or `/intercom` lists sessions; `/alias planner`
  names this session; the agent uses `intercom({action:"list|send|ask|reply"})`
  and `/handover` passes this session to a peer. Typical flow: planner sends a
  task, worker replies with `ask` for clarifications and completion; idle peers
  wake on `always` (default) and busy turns steer.
  `config/pi/intercom/config.json` sets `busyDelivery: "human-first"` so your
  queued message wins over a peer's message; keep `inboundTrigger: "always"`
  for planner-worker delegation, `"replies"` only if peers should wake you
  solely for asks. The tool is prompt-visible (`toolExposure: "direct"`);
  `"deferred"` moves it behind codemode to save prompt space.
- **`pi-hermes-memory`** — persistent memory (global and per-project), session
  search, and secret scanning. `config/pi/hermes-memory-config.json` sets
  `memoryPolicyStyle: "compact"` (less prompt), `lazyInitialization: true`
  (defer sync/index work until first use), background review every 20 turns or
  30 tool calls, and runs background review/consolidation on
  `opencode-go/deepseek-v4.1-flash` at `low` thinking instead of the session
  model. Commands: `/memory-interview`, `/memory-index-sessions`,
  `/memory-sync-markdown`, `/memory-pin`. Memory tools: `memory_add`,
  `memory_search`, `memory_replace`, `memory_remove`, `skill_manage`.

Both config files above need explicit Hjem links in the private dotfiles
(`~/.pi/agent/hermes-memory-config.json`, `~/.pi/agent/intercom/config.json`)
to take effect on the ThinkPad.

## Display

Pi uses its built-in UI. The UI target is decided: `pi-zentui@0.35.0` (the
other candidates are skipped), and the owner will implement an own
Zentui-style UI without external dependencies next. Nothing UI-related is
installed yet; test a replacement UI in a disposable profile with the current
UI packages removed, then promote it to `packages`. Custom theme files are
dropped; `settings.json` uses Pi's system light/dark themes. Starline and Tidy
are removed from the active package list, and `config/pi/starline.json` is no
longer linked by Hjem.

## Evaluated, not adopted

Sweep decisions (rejected runners-up skipped on the owner's call):

- UI: `pi-zentui` chosen as the final target; others skipped; owner will build
  an own dependency-free UI next (not installed yet).
- Web and subagents keep `pi-web-access` and `pi-subagents`.
- The model router is the local `model-router.ts` extension, not a package.
- Awesome-list picks (`@plannotator/pi-extension`,
  `@juicesharp/rpiv-ask-user-question`, `pi-sandbox`, `pi-context-view`, …)
  were skipped on the owner's call.

## Retired

Freeflow, `@bopstack/pi-codegraph`, `pi-rtk-optimizer`,
`pi-progress`, `pi-inline`, `pi-caffeinate`, `speak-like-you-eat`,
`pi-starship`, `pi-starline`, `pi-tidy`, Tirith, and the external
Codex/OpenCode worker definitions are removed from the active configuration.
Pi Pocket remains a separate guest app, not a Pi package.

## Adding or removing extensions

npm packages are owned by the `packages` array in `config/pi/settings.json`. Add
or remove one exact-version entry (or use `pi install npm:name@version` and
review the resulting diff), then restart Pi. The ThinkPad links that file from
the checkout, so no Hjem or test change is needed for an ordinary package swap.

Local extension files and their config folders belong under
`config/pi/extensions/`; the whole directory is linked and packaged, so a new
`.ts` file or subdirectory needs no per-file mapping. Only a file that an
extension requires directly in the agent root (such as `starline.json`) needs an
explicit Hjem entry in the private dotfiles module. The standalone launcher
seeds every packaged default file without a hardcoded list.

Try an additive package for one session with `pi -e npm:name@version`. For a
competing UI that owns the footer or transcript, use a temporary `--agent-dir`
profile with the current UI packages removed rather than changing the daily
settings. Existing standalone profiles are never overwritten; edit them
directly or reset their missing defaults by removing the profile.

After adding, removing, or replacing a Pi extension, start a fresh Pi session
before judging tool errors. A running process keeps already-loaded extension
hooks in memory even when the binary or extension file is gone; for example, a
removed Tirith hook kept blocking shell commands until the session restarted.

## Promotion rule

Before adding a package, check its published Pi peer range against the pinned
Pi version, its entry point, lifecycle hooks, and whether it duplicates an
active tool. One package per function. Record the version and reason here. If
it cannot load on the pinned Pi, keep the current tool and record the blocker.
