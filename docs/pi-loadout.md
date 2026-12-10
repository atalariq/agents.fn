# Pi loadout

`modules/config/pi/settings.json` is the starter and the package snapshot.
`~/.pi/agent/settings.json` is the writable runtime. The snapshot tool moves
only the managed keys between them; see [reference.md](reference.md#pi-sync).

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
come from one place: Home Manager installs the shared library into
`~/.agents/skills`, and the Pi package drops its own `skills` entry when that
shared install is active. A Pi on its own keeps the skills inside the package.
Do not silence a skill collision; two copies of the same slug are the defect.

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

`plannotator-tui` comes from llm-agents and is installed through
`agentsNix.plannotator.enable`; it is a separate review TUI, not a Pi package.

`herdr` (0.9.5 from nixpkgs 26.11) ships from this toolkit with
`agentsNix.herdr.enable`. A Pi session that has to survive closing the terminal,
or that has to be picked up from another machine, runs inside a herdr pane
instead of a bare SSH session. It stays owner-only; guest access goes through Pi
Pocket, not herdr.

## MCP

`modules/config/pi/mcp.json` declares `codegraph` and `context7`. Aven is not in
the global map. It is declared in the private dotfiles checkout at
`~/.dotfiles/.pi/mcp.json`, so only sessions in that project see it:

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
