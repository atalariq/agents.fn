# Pi loadout

`modules/config/pi/settings.json` is the starter and the package snapshot.
`~/.pi/agent/settings.json` is the writable runtime. The snapshot tool moves
only the managed keys between them; see [reference.md](reference.md#pi-sync).

## Active packages

| Package | Why it is here |
| --- | --- |
| `pi-lens@4.6.0` | LSP, linters, and type checks. Advisory mode: formatting and autofix are off in `lens.json`. Replaces `@narumitw/pi-lsp`. |
| `pi-web-access@0.48.0` | Web search and fetch. |
| `pi-multi-skills@1.2.2` | Skill loading for the shared library. |
| `pi-tidy@0.12.0` | Collapses tool calls in the transcript. |
| `@narumitw/pi-tool@0.4.8` | Tool inventory widget. |
| `pi-bifrost@0.5.0` | Model routing. `bifrost/auto` is the default; exact models stay selectable. |
| `pi-subagents@0.90.0` | Async subagents from `nicobailon/pi-subagents`. The old Tintin package stays on disk but is not configured. |
| `pi-open-tui@0.4.10` | Header, footer, and compact tool views. |
| `pi-btw@0.9.0` | Side conversations with read-only tools. |
| `speak-like-you-eat@1.6.1` | Two rewrite cards per answer: Light and ELI5. Enabled in `slye.json`. |
| `pi-agent-browser-native@0.9.65` | Native `agent_browser` tool with a shared isolated profile. Replaces the `agent-browser` MCP server in Pi. |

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

The default model is `opencode-go/deepseek-v4.1-flash`. Planning and review can
still use `openai/gpt-6.2-sol` in OpenCode. If GPT writes in Pi while SLYE is
on, the rewrite is still sent to DeepSeek. For a project that must stay on the
original provider, add a project-level `slye.json` that disables automatic
rewriting, or turn SLYE off for that session.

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
