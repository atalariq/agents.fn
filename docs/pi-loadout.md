# Pi loadout

`modules/config/pi/settings.json` is the tracked starter; `scripts/link.sh`
links it to `~/.pi/agent/settings.json`. Edit the tracked file and restart Pi.
See [reference.md](reference.md#pi-config-and-runtime).

## Active packages

| Package | Why it is here |
| --- | --- |
| `pi-lens@4.6.0` | LSP, linters, and type checks. Advisory mode: formatting and autofix are off in `modules/config/pi-lens/config.json`. Replaces `@narumitw/pi-lsp`. |
| `pi-web-access@0.48.0` | Web search and fetch. |
| `pi-multi-skills@1.2.2` | Skill loading for the shared library. |
| `pi-tidy@0.12.0` | Collapses tool calls in the transcript. |
| `@narumitw/pi-tool@0.4.8` | Tool inventory widget. |
| `@yeliu84/pi-model-router@0.5.9` | Model routing. `router/auto` is the default; each tier pins its own model and thinking level. |
| `pi-subagents@0.90.0` | Async subagents from `nicobailon/pi-subagents`. The old Tintin package stays on disk but is not configured. |
| `pi-open-tui@0.4.10` | Header, footer, and compact tool views. `open-tui.json` keeps the model, context, token, and cost rows and drops the runtime and live-speed repeats. |
| `pi-btw@0.9.0` | Side conversations with read-only tools. |
| `speak-like-you-eat@1.6.1` | Two rewrite cards per answer: Light and ELI5. Automatic rewriting is off in `slye.json`; the manual `/slye` command stays available. |
| `pi-agent-browser-native@0.9.65` | Native `agent_browser` tool with a shared isolated profile. Replaces the `agent-browser` MCP server in Pi. |

## Display and startup

The starter profile uses the `gruvbox-material-dark` theme, with `flexoki` as
the light alternative; `everforest` was removed because it reads too dim at
the same terminal brightness. `quietStartup: "header"` keeps the header and
skill warnings visible and condenses only the loaded-resource listing. Skills
come from one place: install the shared library once with
`npx skills add atalariq/agents.fn`, or point `pi-multi-skills` at this
repository. The Pi package manifest no longer registers its own `skills` entry,
so the same slug cannot load twice. Do not silence a skill collision; two
copies of the same slug are the defect.

The footer is one quiet row: directory, branch and status, then model, context,
and cost, with Nerd icons (`icons.mode: "nerd"`). Runtime detection, live tokens
per second, and the detached-commit tag are off; extension statuses keep their
own row. `extensions/ssh-host.ts` adds `on <host>` after the git segment only
when `SSH_CONNECTION` is set, so a server session is recognizable without
showing a hostname on the laptop. Set `AGENTS_SSH_HOST_LABEL=0` to drop it.

Prompt snippets live in `snippets/` and are exposed by `extensions/snippets.ts`:
`/snippet` lists them, `/snippet <name>` inserts one into the editor.

## Model choice and prompt cache

`router/auto` is the default for short turns: the high and medium tiers use
`openai/gpt-6.2-sol` with different thinking levels, and the low tier uses
`opencode-go/deepseek-v4.1-flash` with thinking off. The profile caps a session
at `maxSessionBudget` in `model-router.json`. For a long session, select
`openai/gpt-6.2-sol` directly in `/model`; that pins the exact model instead of
letting routing pick the last-used one. Keep one provider on a long session:
switching models fragments the prompt cache, and returning does not re-cache
what changed. Pi caps Sol and Astra at 272K input tokens while OpenAI lists a
larger window; above that boundary the provider bills the whole request at the
higher rate. Compact at a subtask boundary rather than every few turns. Pool,
classifier, and cache-lifetime changes are separate decisions.

## Retired or held

| Item | State |
| --- | --- |
| `@narumitw/pi-plan-mode` | Removed. Pi runs in Normal mode; use `grilling` and `writing-plans`. |
| `agent-browser` MCP server | Removed from Pi. The native extension replaces it. OpenCode keeps the MCP server. |
| `pi-rtk-optimizer` | Held. Its published peer range is Pi 0.7x to 0.8x; the laptop runs 1.8. Keep the existing RTK hook. |
| `pi-pocket` | Separate local app, not a Pi package. Run `npx pi-pocket` from the the workstation when needed. No global install. |
| `pi-markdown-preview`, `pi-compass`, `pi-hermes-memory`, `pi-freeflow`, `pi-advisor` | Held. Re-evaluate only when a real need appears. |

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

`modules/config/pi/mcp.json` declares `context7` globally. Aven is not in that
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
