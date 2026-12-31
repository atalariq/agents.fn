# Pi loadout

`config/pi/settings.json` is the tracked starter. On the ThinkPad Hjem links it
to `~/.pi/agent/settings.json`; the standalone `nix run .#pi` profile starts
there and keeps its own writable state under
`${XDG_STATE_HOME:-~/.local/state}/pi/standalone/agent`. Auth, sessions, MCP
auth, project trust, and npm caches stay in the profile that owns them.

## Active packages

| Package | Why it is here |
| --- | --- |
| `pi-lens@4.9.0` | LSP, diagnostics, structural rules, formatters, and type checks. |
| `pi-mcp-adapter@7.0.1` | The only MCP client. Shared `.mcp.json` files work with Claude Code; built-in MCP stays disabled. |
| `pi-web-access@0.49.0` | Web search, source fetching, and evidence collection. |
| `pi-subagents@0.91.0` | Background delegation and worktree isolation for the native Pi roles. |
| `pi-agent-browser-native@0.9.98` | Native browser tool with a shared isolated profile instead of the MCP server. |
| `@opencode/console@0.1.18` | Console integration, inactive until a profile signs in to a workspace. |
| `pi-blackhole@0.6.2` | Deterministic compaction, observational memory, and recall for long sessions. |
| `@ff-labs/pi-fff@0.12.1` | SIMD fuzzy file and content search; `override` mode replaces `grep`/`find` and adds `multi_grep`; native binding verified on this host. |
| `@pathguided/modulator` (`git:github.com/PathGuided/modulator@836c4d4c775d30ad53a435333069a2600e2366db`) | Event-driven runtime rules, completion gates, and isolated review checks for Pi 1.12+; pinned to a full commit SHA via Pi's `git:` package spec. |
| `pi-claude-bridge@0.13.4` | Claude models on a Claude subscription, through the official Agent SDK. Opt-in per session; see below. |

Local extensions under `config/pi/extensions/` replace the former packages:
`ui.ts` (pi-open-tui base with telemetry kept and a compact tool-call renderer),
`tasklist.ts`, `goal-loop.ts`, `review-loop/`, `session-tools.ts`, `away.ts`,
`next-prompt.ts`, `analytics.ts`, `heads-up.ts`, and `guard.ts`.
Tool calls render as one compact call/result summary; edit and write diffs stay
visible, nested `codemode` calls are summarized, errors are never hidden, and
`ctrl+o` expands full output. The local guard masks high-confidence credentials
and advises on destructive shell commands without blocking them. `heads-up`
adds a second-look widget after tasks that used at least three tools.

`pi-fff.json` enables `override` mode and disables home-directory scanning.
It is a root config file and must be linked to `~/.pi/agent/pi-fff.json` by the
private Hjem configuration alongside the other root config files.

## Roles and limits

`config/pi/agents/` defines five native Pi roles: `scout`, `researcher`,
`implementer`, `reviewer`, and `tester`. Built-in external worker profiles are
disabled. The Pi main session owns planning and design with the maintainer.

ThinkPad settings select explicit models and thinking levels per role in
`subagents.agentOverrides`: `scout`, `researcher`, and `tester` run
`opencode-go/deepseek-v4.1-flash` at low; `implementer` and `reviewer` run the
same model at high. Tester stays on the cheap
1M model because it executes checks and reports evidence. Planning and
implementation default to 1M-context models; OpenAI models stay behind the
explicit `router/openai` preset. The standalone profile removes those
overrides when it seeds settings, so roles inherit the user's selected session
model unless a launch overrides it. A missing model fails the role; nothing
switches providers silently.

`config/pi/extensions/subagent/config.json` starts with at most 3 active
children, 8 spawns per run, and 24 per parent session. Reviewer is the only role
allowed to delegate, and only to researcher. Implementer is the only role that
edits source; tester runs checks and returns evidence; scout, researcher, and
reviewer are read-only.

## Default model and workhorse guard

The tracked default is the physical model `deepseek/deepseek-flash` at
`thinking: high` (`defaultProvider: "deepseek"`, `defaultModel: "deepseek-flash"`).
Switch models or reasoning effort explicitly with `/model` and `/thinking`.

`config/pi/extensions/workhorse-guard.ts` provides three zero-overhead runtime
guards (zero tokens added on healthy turns):

- `block-root-traversal`: refuses `find`/`ls`/`grep`/`multi_grep` calls targeting `/`, `$HOME`, or escaping outside the repository root.
- `edit-mismatch` recovery: when an `edit` fails to match target text, appends a bounded numbered excerpt around the closest matching lines so the next turn recovers cleanly.
- `offload-large-output`: writes tool outputs larger than 16 KiB to `${XDG_STATE_HOME:-~/.local/state}/pi/offload/` (mode `0600`, outside the checkout) and returns a compact error-preserving head/error/tail summary with the offload path.

## Claude subscription models

`pi-claude-bridge` adds `claude-bridge/<model>` entries to `/model`. It uses the
Claude Code login (`claude auth login`), not Pi's `/login`. The `anthropic/...`
entries are Pi's own provider and bill an API key. No role or default uses the
bridge, so the plan quota is spent only when you pick one of its models.

When the Pi and Claude harnesses are both enabled, the Nix module writes
`~/.pi/agent/claude-bridge.json`. It points the bridge at the packaged `claude`
instead of the copy bundled with the SDK, which is a different version and needs
`nix-ld` on NixOS. It also sets `userSettings: false`, so Claude Code hooks and plugins do not run on top of
Pi's extensions. The standalone profile leaves the package out.

- Claude Code permission rules do not apply here. Pi runs the tools, and
  `guard.ts` only advises.
- Users report that Agent SDK traffic drains the 5-hour quota about twice as
  fast as interactive Claude Code
  ([claude-code#97074](https://github.com/anthropics/claude-code/issues/97074)).
- An exported `ANTHROPIC_API_KEY` or `ANTHROPIC_BASE_URL` overrides the login.
- The npm install takes about 360 MB, mostly the SDK's unused binary.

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
`anymd`, `codegraph`, and `context7` so `pi-subagents` can resolve their `mcp:`
selectors from the metadata cache. `anymd` runs its local stdio MCP server with
`MCP_PDF_OCR_PRESET=tesseract-tsv` and allows reads under `$HOME`. The
`pi-runtime` wrapper puts `anymd`, Tesseract with `eng` and `ind` data, and
Poppler on PATH. There is no separate `config/pi/mcp.json`; built-in MCP stays
disabled in `settings.json`, so the adapter config is the only global copy.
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

Project servers are not trusted or connected automatically. OpenCode Console is
the `@opencode/console` extension: it is installed by default and stays inactive
until a profile deliberately signs in to a workspace.

## Extension playbooks

- **`goal-loop.ts`** — `/goal all tests pass`, then Pi stops only when a check
  of the conversation verifies the condition. On Linux, an active goal uses
  `systemd-inhibit` to block system sleep while allowing the display to sleep;
  an unavailable inhibitor raises a warning without stopping the goal. `/goal` shows it, `/goal clear`
  drops it. Limits: `/goal --cost 10 --time 8h [--turns 20] <condition>`; pause
  with Escape or three tool-less turns; `/goal help` prints examples. Limits
  stop new work and are rechecked before every continuation. The check runs on the current model at the current
  thinking level to reuse the prompt cache. Optional settings:
  `"goal": { "checkModel": "provider/model", "maxTurns": 12 }`. See
  `tasklist.ts` for plan items.
- **`xmsg.ts`** (local) — cross-harness message bridge (`sini/xmsg`, MIT) over
  Unix domain sockets (`http.sock`, `agent.sock`, `register.sock`). Exposes
  `list`, `send`, `reply`, `replies`, and `release_awaited` to talk with live
  Pi, AGY, Claude Code, OpenCode, and Codex sessions. Incoming `[xmsg]`
  envelopes arrive with `expandPromptTemplates: false` and route to
  `implement`. Portable handoffs stay in `.local/handoff/<slug>.md` via
  `handoff-write`/`handoff-read`. *(On Linux, Codex `0.179.0` sets
  `PR_SET_DUMPABLE=0`, so `xmsg serve` rejects `--codex-exe` attestation unless
  run with `CAP_SYS_PTRACE` or invoked via the `xmsg` CLI.)*
- **`session-tools.ts`** (local) — seven tools for multi-session work:
  `set_session_name` (use `#N Stage — title` so the session selector shows the
  stage), `get_session_name`, `read_session` (page backward with `offset` and
  `limit`, use `elide_user_text: true` to shrink old turns),
  `read_parent_session` in subagents, `read_session_file`,
  `list_session_files`, `list_subagent_sessions`. Name a session with
  `set_session_name` at its first substantive turn: `title.ts` and `notify.ts`
  prefer that name for the tab title and notifications, and
  their fallback strips injected `<skill …>` blocks from the first prompt line
  when no session name is set.
- **`pi-blackhole`** — deterministic compaction with observational memory and
  session recall. `config/pi/pi-blackhole/pi-blackhole-config.json` selects
  `opencode-go/deepseek-v4.1-flash` at `low` thinking for background workers;
  session-model fallback stays off. Use `/blackhole` to compact,
  `/blackhole-memory` to inspect the pipeline, and `/blackhole-recall` or the
  `recall` tool to search the current session. Worker calls incur model costs.
  This replaces Hermes, not its cross-session memory and search capabilities;
  existing Hermes data is left untouched.

Root config files above need explicit Hjem links in the private dotfiles
(`~/.pi/agent/pi-blackhole/pi-blackhole-config.json` and
`~/.pi/agent/pi-fff.json`). Local extension configs under
`~/.pi/agent/extensions/` are linked as a directory.

- **`review-loop/`** — `/review-start [focus]`, `/review-plan [focus]`,
  `/review-status`, `/review-exit`, `/review-max <n>`, `/review-auto
  [on|off|focus]`, `/review-fresh [on|off]`. After each reply it sends the next
  review prompt until `No issues found.` or the iteration cap; use fresh context
  for independent passes. Prompt templates `/double-check` and
  `/double-check-plan` are one-shot entry points.
- **`guard.ts`** — local lightweight guard. Masks high-confidence credentials in
  model-visible text and tool output, and appends a warning to destructive bash
  commands via `tool_call`/`tool_result`; it never blocks. Settings under
  `"guard": { "enabled": true, "maskCredentials": true, "adviseDestructive": true }`.
  `/guard` shows its status.
- **`heads-up.ts`** — after a task with at least three tool results, asks the
  current model for one overlooked risk and shows a `✦ heads-up` widget; set
  `"headsUp": { "send": true }` to send the note back to Pi as a user message.
  It skips when a goal is active.


## Display

Pi uses the local `ui.ts` extension, adapted from `pi-open-tui` (MIT) with turn
telemetry kept (TPS, TTFT, stalls, tokens, cost rate), header, footer, framed
editor, thinking peek, and copy buttons. Built-in tools use a compact
pi-tidy/pi-polish-style summary: one line per call/result, colored edit/write
diffs, visible errors and codemode nested-call summaries, and `ctrl+o` for full
output. Structured extension tools keep their native renderers.
`open-tui.json` and `/open-tui` configure the shell. `grep`/`find`/`multi_grep`
come from `@ff-labs/pi-fff` in `override` mode. `config/pi/pi-fff.json`
disables home-directory scanning. `guard.ts` masks credentials before the model
sees them and appends non-blocking advice for destructive shell commands;
`heads-up.ts` adds an optional second-look note after tool-heavy tasks.

## Evaluated, not adopted

Sweep decisions (rejected runners-up skipped on the maintainer's call):

- UI: local `ui.ts` extension; external `pi-zentui`/`pi-declutter` removed.
- Web and subagents keep `pi-web-access` and `pi-subagents`; `pi-web-search`
  rejected because it lacks fetch/source tools and needs provider-native model
  search.
- Local `model-router.ts` was retired in favor of physical default `deepseek/deepseek-flash` (`high`) plus `workhorse-guard.ts`.
- Awesome-list picks (`@plannotator/pi-extension`,
  `@juicesharp/rpiv-ask-user-question`, `pi-sandbox`, `pi-context-view`, …)
  were skipped on the maintainer's call.

## Retired

Freeflow, `@bopstack/pi-codegraph`, `pi-rtk-optimizer`,
`pi-progress`, `pi-inline`, `pi-caffeinate`, `speak-like-you-eat`,
`pi-starship`, `pi-starline`, `pi-tidy`, Tirith, `pi-warden`, `pi-btw`,
`pi-away`, `pi-goal-loop`, `pi-next-prompt`, `pi-tasklist`, `pi-declutter`,
`pi-zentui`, `@gotgenes/pi-session-tools`, `@narumitw/pi-analytics`, and the
external Codex/OpenCode worker definitions are removed from the active
configuration. Pi Pocket remains a separate guest app, not a Pi package.

## Slash commands

Type `/` in Pi's editor to search the commands loaded in the current session.
This is the quick map; `docs/reference.md` lists skills and the installed
packages. Commands marked TUI need the interactive terminal.

### Built-in Pi

| Command | Use / best practice |
| --- | --- |
| `/settings` | Open Pi settings. Use `/reload` after changing discovered resources. |
| `/model [provider/model]` | Select a model (`deepseek/deepseek-flash` is the default); avoid repeated mid-session physical model switches on a large cached session. |
| `/thinking [level]` | Set the reasoning effort directly (`high` by default on `deepseek/deepseek-flash`). |
| `/scoped-models` | Choose models available to Ctrl+P cycling. Keep only models you actually switch between. |
| `/login [provider]`, `/logout` | Manage provider auth. Never paste tokens into the repository. |
| `/llama` | Manage configured local llama.cpp models. |
| `/new`, `/resume`, `/import <path>` | Start, resume, or import a session; `/new` for a clean phase is often cheaper than switching models on a huge context. |
| `/name [name]` | Name the session; `/session` shows current session stats; `/copy` copies the last assistant reply. |
| `/tree`, `/fork`, `/clone` | Navigate/fork the session tree. Use `/fork` before exploring an alternative branch. |
| `/compact [instructions]` | Compact now, optionally with focus instructions. Prefer before switching models or after a plan is settled. |
| `/export [path]`, `/share`, `/bug [description]` | Export/share a session or prepare a bug report. Review secrets/paths first; `/share` publishes a viewer link. |
| `/trust` | Save a project trust decision; only trust repositories you have reviewed. |
| `/mcp` | Manage MCP servers and exposure; `/mcp-auth` from the adapter handles OAuth. |
| `/reload`, `/hotkeys`, `/changelog`, `/quit` | Reload resources, show shortcuts, read changes, or quit. |

### Local extensions

| Command | Use / best practice |
| --- | --- |
| `/open-tui` (TUI) | Open local UI settings (header, footer, icons, thinking peek, telemetry, copy buttons). Settings apply live. |
| `/tasks` or `alt+t` (TUI) | Show the task-list card and goal. Use `todo` for work with 3+ steps; the list survives compaction and clears after two untouched prompts unless a goal is active. |
| `/goal [--cost 10] [--time 8h] [--turns 20] <condition>` | Start an autonomous verify loop with an observable finish condition, e.g. `just test` exits 0 and only intended files changed. Set after giving the task/plan; `/goal help` lists examples; `/goal clear` stops; Escape pauses. |
| `/recap` | Write a recap now. Automatic idle recap is opt-in with `"away": { "auto": true }`. |
| `/analytics` (TUI only) | Open local content-free analytics (Overview, Skills, Tools, Reliability, Responses, Data). `1–4` switch range, `←/→` switch range, `Tab` view, `c` clear on Data only when storage is ready. |
| `/guard` | Show local guard status (credential masking, destructive-command advice). Guard never blocks; advise settings live under `"guard"`. |
| `/review-start [focus]` | Start the review loop after implementation; add focus text such as `"check error handling and tests"`. It repeats until `No issues found.` or `/review-max`. |
| `/review-plan [focus]` | Review/fix a plan or spec document with fresh eyes; it does not edit code. |
| `/review-status`, `/review-exit`, `/review-max <n>` | Inspect, stop early, or cap the review loop (default 7). |
| `/review-fresh [on|off]` | Strip prior review iterations from context so each pass is independent. |
| `/review-auto [on|off|<focus>]` | Enable/disable phrase-triggered starts; off by default. Keep off unless you type `implement the plan`-style triggers intentionally. |
| `/double-check`, `/double-check-plan` | Prompt templates from the review loop: one-shot implementation review or plan/spec review. Pair with `/review-auto on` when you want the phrase to start a loop. |
| `/skills [hide <names> | show <names> | reset]` | Insert a skill, or hide/show skills in this session's prompt. Use `hide` when the skill index crowds context. |
| `/implement-fresh [slug]` | Write a local handoff brief to `.local/handoff/<slug>.md` and print the next command for a fresh session. |
| `/skill:<name> [args]` | Invoke a library skill. Manual-only: `/skill:ship`, `/skill:retro`, `/skill:card-approve`; `/skill:grilling`, `/skill:writing-plans`, `/skill:verify`, `/skill:review-diff` are common loop companions. |

### Extension commands

| Source | Commands / purpose / best practice |
| --- | --- |
| `pi-lens` | `/lens-health`, `/lens-toggle`, `/lens-tools`, `/lens-map`, `/lens-tdi`, `/lens-perf`, `/lens-context-toggle`, `/lens-widget-toggle`, `/lens-allow-edit`. Start with `/lens-health` if diagnostics are missing; inspect `/lens-tools` before changing tool availability. |
| `pi-subagents` | `/subagents`, `/run`, `/prompt-workflow`, `/subagents-guide`, `/subagents-doctor`, `/subagents-models`, `/subagents-profiles`, `/subagents-fleet`, `/subagents-watchdog`, `/subagents-steer <id> <message>`, `/subagents-stop <id>`, `/subagents-detach`, `/subagents-inspect-rpc`, `/subagents-generate-profiles`, `/subagents-load-profile`, `/subagents-check-profile`, `/subagents-refine`, `/subagents-refresh-provider-models`, `/subagent-cost`, `/pi-subagents-bridge`. Use `/subagents-guide` for workflow syntax, `/subagents-doctor` for setup, `/subagents-stop` to stop a runaway child; delegate through the `subagent` tool rather than slash commands for normal work. |
| `pi-web-access` | `/websearch`, `/curator`, `/search`, `/google-account`. Use the `web_search`/`fetch_content`/`source_check` tools for research; `/curator` only when reviewing stored search results. |
| `pi-blackhole` | `/blackhole` compacts, `/blackhole-memory` shows worker status, and `/blackhole-recall` searches earlier session history. |
| `@ff-labs/pi-fff` | `/fff-health`, `/fff-mode [tools-and-ui|tools-only|override]`, `/fff-rescan`. `override` replaces `grep`/`find` and takes effect after `/reload`; `/fff-health` confirms the index and DB. |
| `pi-agent-browser-native` | `/browser-auth [url] [--profile <name>] [--headless]` open the shared browser once for sign-in. |
| `pi-mcp-adapter` | `/mcp-auth <server>` authenticate an MCP server over OAuth; `/mcp` (Pi) manages servers. |

## Adding or removing extensions

External packages are owned by the `packages` array in `config/pi/settings.json`.
Add or remove one pinned entry—either an exact npm version (`npm:name@x.y.z`) or
a `git:` source pinned to a full 40-character commit SHA
(`git:host/owner/repo@<40-hex-sha>`)—then restart Pi. The ThinkPad links that
file from the checkout, so no Hjem mapping or test change is needed for an
ordinary package swap or pinned version bump.

Local extension files and their config folders belong under
`config/pi/extensions/`; the whole directory is linked and packaged, so a new
`.ts` file or subdirectory needs no per-file mapping. Only a file that an
extension requires directly in the agent root (such as `pi-fff.json`) needs an
explicit allowlist entry and Hjem link in the private dotfiles module. The standalone launcher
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
