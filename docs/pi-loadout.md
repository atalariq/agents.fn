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
| `pi-subagents@0.90.0` | Background delegation and worktree isolation for the native Pi roles. |
| `pi-btw@0.9.0` | Side conversations with read-only tools. |
| `pi-agent-browser-native@0.9.65` | Native browser tool with a shared isolated profile instead of the MCP server. |
| `@opencode/console@0.1.18` | Console integration, inactive until a profile signs in to a workspace. |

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

`config/pi/mcp-adapter.json` is the canonical global adapter config: it declares
`codegraph` and `context7` so `pi-subagents` can resolve their `mcp:` selectors
from the metadata cache. `config/pi/mcp.json` remains as Pi's CLI-facing copy.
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

## Display

Pi uses its built-in UI while UI alternatives are evaluated. Starline and Tidy
are removed from the active package list, and `config/pi/starline.json` is no
longer linked by Hjem. Test a replacement UI in a disposable profile with the
current UI packages removed, then promote it to `packages`.

## Retired

Model router, Freeflow, `@bopstack/pi-codegraph`, `pi-rtk-optimizer`,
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
