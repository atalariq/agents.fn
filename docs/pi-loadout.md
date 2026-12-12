# Pi loadout

`config/pi/settings.json` is the tracked starter; `scripts/link.sh`
links it to `~/.pi/agent/settings.json`. Edit the tracked file and restart Pi.
See [reference.md](reference.md#pi-config-and-runtime).

## Active packages

| Package | Why it is here |
| --- | --- |
| `pi-lens@4.6.0` | LSP, linters, and type checks. Advisory mode: formatting and autofix are off in `config/pi-lens/config.json`. Replaces `@narumitw/pi-lsp`. |
| `@narumitw/pi-analytics@0.50.8` | Content-free local metrics through `/analytics`: response cycles, LLM calls, tool errors, skill activations, provider reliability. Writes JSONL under `<agent-dir>/pi-analytics/` and sends nothing. |
| `@narumitw/pi-caffeinate@0.49.21` | Keeps the machine awake while a run is active. |
| `@narumitw/pi-progress@0.8.7` | Branch-aware multi-step progress, used by the `update_progress` tool. |
| `pi-mcp-adapter@7.0.1` | The only MCP client. `extensions: ["-builtin:mcp"]` keeps Pi's own MCP loader out so servers connect once. |
| `pi-rtk-optimizer@0.9.0` | RTK command rewriting and read-output compaction. Its published peer range stops at Pi 0.80 while this host runs 1.8, so it is the first suspect if a tool result looks truncated. |
| `pi-web-access@0.48.0` | Web search and fetch. |
| Local `extensions/multi-skills.ts` | Explicit inline and chained skill invocation, plus session-local visibility. |
| `pi-tidy@0.12.0` | Collapses tool calls in the transcript. |
| `@yeliu84/pi-model-router@0.5.9` | Model routing. `router/auto` is the default; each tier pins its own model and thinking level. |
| `pi-subagents@0.90.0` | Async subagents from `nicobailon/pi-subagents`. The old Tintin package stays on disk but is not configured. |
| `@narumitw/pi-starship@0.70.0` | One footer owner. Replaces Open TUI. `pi-starship.toml` is copied, not linked; see below. |
| `@narumitw/pi-usage@0.71.1` | Provider quota and reset times through `/usage`. |
| `@narumitw/pi-inline@0.10.1` | File-link previews in the fullscreen transcript. |
| `@bopstack/pi-codegraph@0.2.0` | Native CodeGraph adapter. Off by default; use `pi --tools +codegraph` in an indexed project with the CodeGraph CLI on PATH. |
| `pi-freeflow@1.45.0` | Registers the `freeflow/*` provider: 30 models in Pi across OpenCode Zen, KiloCode, Cline, and OVHcloud (the README advertises 32). Nothing leaves the machine until you pick one of those models. |
| `pi-btw@0.9.0` | Side conversations with read-only tools. |
| `speak-like-you-eat@1.6.1` | Two rewrite cards per answer: Light and ELI5. Automatic rewriting is off in `slye.json`; the manual `/slye` command stays available. |
| `pi-agent-browser-native@0.9.65` | Native `agent_browser` tool with a shared isolated profile. Replaces the `agent-browser` MCP server in Pi. |

## Display and startup

The starter profile uses the `gruvbox-material-dark` theme, with `flexoki` as
the light alternative; `everforest` was removed because it reads too dim at
the same terminal brightness. `quietStartup: "header"` keeps the header and
skill warnings visible and condenses only the loaded-resource listing. Skills
come from one place: install the shared library once with
`npx skills add atalariq/agents.fn`. Pi owns discovery, precedence, and trust.
Use `$review-plan` or `/skill:review-plan` inline, or chain several markers in
one prompt. `/skills` inserts a marker; `/skills hide <name...>` removes entries
from the automatic skill prompt without disabling explicit invocation.
`/skills show <name...>` and `/skills reset` undo session-local changes. Native
`disable-model-invocation` frontmatter still takes precedence. Do not silence
a skill collision; two copies of the same slug are the defect.

The Starship footer shows directory, branch and status, model, context, cost,
and extension statuses. Its settings file must be a regular file:
`readConfigDocumentSnapshot` rejects a symlink by design, so the manifest does
not link it. Copy the tracked seed once with
`cp config/pi/pi-starship.toml ~/.pi/agent/pi-starship.toml`, and copy it back
the other way after editing the footer through `/starship`. Icons come from
Nerd Font glyphs, not emoji: folder `f07b`, branch `f418`, model `π`, context
`f035b`.

`extensions/ssh-host.ts` adds an `on <host>` status row only when
`SSH_CONNECTION` is set, so a server session is recognizable without showing a
hostname on the laptop. Set `AGENTS_SSH_HOST_LABEL=0` to hide it.

Prompt snippets live in `snippets/` and are exposed by `extensions/snippets.ts`:
`/snippet` lists them, `/snippet <name>` inserts one into the editor.

## Model choice and prompt cache

`enabledModels` is unset on purpose, so `/model` lists every model the
configured providers expose. `defaultModel` still decides the starting model;
the list is for exploration, not a recommendation.

`router/auto` uses DeepSeek Flash at max, high, or low effort. No fallback
silently switches the session to a smaller window. This favors context
continuity over an automatic backup when DeepSeek is unavailable. Muse Ember
remains selectable for direct testing. For hard planning or review, open a new
session and select Sol directly, or choose the explicit `router/openai` profile.

Use a brief with paths, constraints, and acceptance tests to hand off from
planning to implementation. Native auto-compaction keeps Pi's default reserve
with larger recent-message budgets for the long-context models. Compact at a
subtask boundary if needed. Long-context catalog overrides, remote compaction,
and persistent memory are not enabled by default; validate them separately
before adding another extension that changes the model-visible transcript.

`freeflow/*` is a separate data path. Those models run on third-party free
tiers, so the prompt and code you send reach that provider, not your paid
accounts. `pi-freeflow` also ships a relay pool and account pooling whose
documented purpose is spreading requests across IPs and logins to stay under
free-tier limits; leave those off. Use the provider to compare models, then go
back to a paid model for real work.

## Tools

`defaultTools` keeps `read`, `bash`, `edit`, `write`, `codemode`,
`tool_search`, and `grep`, and registers `codegraph` inactive. `find` and `ls`
were dropped: they cost about 270 tokens per request and `bash` covers both,
with Pi's bash guidance naming the replacement commands. CodeGraph stays
behind `--tools +codegraph` because its 18 tool declarations are the largest
item in a session that never touches the graph.

## Retired or held

| Item | State |
| --- | --- |
| `@narumitw/pi-plan-mode` | Removed. Pi runs in Normal mode; use `grilling` and `writing-plans`. |
| `agent-browser` MCP server | Removed from Pi. The native extension replaces it. OpenCode keeps the MCP server. |
| `pi-rtk-optimizer` | Held. Its published peer range is Pi 0.7x to 0.8x; the laptop runs 1.8. Keep the existing RTK hook. |
| `pi-pocket` | Separate local app, not a Pi package. Run `npx pi-pocket` from the the workstation when needed. No global install. |
| `pi-markdown-preview`, `pi-compass`, `pi-hermes-memory`, `pi-advisor` | Held. Re-evaluate only when a real need appears. |

## SLYE

SLYE rewrites a completed answer into two companion cards. It does not improve
the answer, plan the work, or change a questionnaire. The original answer stays
in the transcript. On Pi, each eligible rewrite makes two provider requests.

The default model is `opencode-go/deepseek-v4.1-flash`. A fresh profile starts
with `enabled: false`: run `/slye` for one rewrite or `/slye on` for the current
session. Planning and review can still use `openai/gpt-6.2-sol` in OpenCode. If
GPT writes in Pi while SLYE is on, the rewrite is still sent to DeepSeek.

## Host sessions

This toolkit no longer installs a separate review TUI or a session multiplexer.
Run the harness in whatever pane or terminal survives the connection; Pi Pocket
remains the guest path. Install those tools yourself if a workflow needs them,
and add a recipe here only when the dependency has a real consumer.

## MCP

Pi uses `pi-mcp-adapter` to read shared project-root `.mcp.json` files.
Its built-in MCP extension is disabled so only one extension connects to the
servers. Project servers still require approval.

`config/pi/mcp.json` declares `context7` globally. Aven is not in that
map. Declare it in a project's `.mcp.json` to use it only
in that project:

```json
{
  "mcpServers": {
    "aven": {
      "command": "aven",
      "args": ["mcp"]
    }
  }
}
```

The private repository keeps its own `mcp-nixos` entry. Do not copy Aven into
the global map or into another harness.

## Promotion rule

Before adding a package, check its published Pi peer range against the installed
Pi version, its entry point, its lifecycle hooks, and whether it duplicates a
tool that is already active. One package per function. Record the version and
the reason here. If the package cannot load on the installed Pi, keep the
current tool and write down the blocker.
