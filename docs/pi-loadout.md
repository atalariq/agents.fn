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
| `@narumitw/pi-analytics@0.50.8` | Local content-free metrics: response cycles, tool failures, skills, provider reliability. |
| `pi-mcp-adapter@7.0.1` | The only MCP client. Shared `.mcp.json` files work with Claude Code; built-in MCP stays disabled. |
| `pi-web-access@0.48.0` | Web search, source fetching, and evidence collection. |
| `pi-tidy@0.14.0` | Folds transcript tool calls while keeping edits, errors, and background work visible. |
| `pi-starline@0.14.0` | Informative clickable footer replacing `pi-starship`. Settings live in `config/pi/starline.json`. |
| `pi-subagents@0.90.0` | Background delegation and worktree isolation for the native Pi roles. |
| `pi-btw@0.9.0` | Side conversations with read-only tools. |
| `pi-agent-browser-native@0.9.65` | Native browser tool with a shared isolated profile instead of the MCP server. |

## Roles and limits

`config/pi/agents/` defines five native Pi roles: `scout`, `researcher`,
`implementer`, `reviewer`, and `tester`. Built-in external worker profiles are
disabled. The Pi main session owns planning and design with the owner.

ThinkPad settings select explicit models and thinking levels per role in
`subagents.agentOverrides`. The standalone profile removes those overrides when
it seeds settings, so roles inherit the user's selected session model unless a
launch overrides it. A missing model fails the role; nothing switches providers
silently.

`config/pi/extensions/subagent/config.json` starts with at most 3 active
children, 8 spawns per run, and 24 per parent session. Reviewer is the only role
allowed to delegate, and only to researcher. Implementer is the only role that
edits source; tester runs checks and returns evidence; scout, researcher, and
reviewer are read-only.

## Tools, context, and caching

`defaultTools` keeps `read`, `bash`, `edit`, `write`, `codemode`,
`tool_search`, and `grep`. CodeGraph is obtained through MCP instead of a
Pi-only wrapper. `pi-lens` supplies LSP and search tools. RTK is a binary plus
the upstream Pi hook in `extensions/rtk.ts`; it only rewrites bash commands and
does not replace `pi-rtk-optimizer`'s read/grep compaction.

Native automatic compaction is enabled. Per-model recent-token budgets remain
in `compaction.modelOverrides`. Snippets honor the active agent directory.

## MCP

`config/pi/mcp.json` declares global `context7`. Per-project servers belong in a
project-root `.mcp.json`, shared with Claude Code:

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
the `@opencode/console` extension and is enabled only in a profile deliberately
connected to a workspace; it is not a default package.

## Display

Starline owns the footer and editor chrome; Tidy owns transcript folding. Both
are started by Pi from the configured packages. `config/pi/starline.json` shows
cwd, git, model, thinking level, context, cost, and extension status. The
Starline `/starline` menu writes local changes; copy accepted changes back to
the tracked file when they belong in the shared default.

## Retired

Model router, Freeflow, `@bopstack/pi-codegraph`, `pi-rtk-optimizer`,
`pi-progress`, `pi-inline`, `pi-caffeinate`, `speak-like-you-eat`,
`pi-starship`, Tirith, and the external Codex/OpenCode worker definitions are
removed from the configuration. Pi Pocket remains a separate guest app, not a
Pi package.

## Promotion rule

Before adding a package, check its published Pi peer range against the pinned
Pi version, its entry point, lifecycle hooks, and whether it duplicates an
active tool. One package per function. Record the version and reason here. If
it cannot load on the pinned Pi, keep the current tool and record the blocker.
