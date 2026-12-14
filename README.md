# agents.fn

Portable agent configuration: shared skills, harness settings, and the small
package set the workflow actually uses. Pi is the primary harness; OpenCode is
the second. There is no Home Manager module: the config is linked by a plain
symlink installer, or declared by Hjem in the private host flake.

## Prerequisites

- `bash` and `git` for the installer and its tests, `python3` for the
  maintenance scripts (`nix develop` or direnv provides it).
- Nix is optional: only the flake outputs need it.
- Nothing here needs Node; the Pi extension packages are installed by the
  harness itself.
- A project-local MCP server that needs `uvx` or `npx` uses the host runners.
  A project pin only applies when the harness inherits the project environment.

## Install without Nix

```sh
git clone https://github.com/atalariq/agents.fn ~/agents.fn
cd ~/agents.fn
./scripts/link.sh --dry-run
./scripts/link.sh
```

That links only config files: `~/.pi/agent/settings.json`, the extensions,
prompts, themes, snippets, the shared `AGENTS.md`, and the OpenCode, Claude and
Codex settings. Auth, sessions, MCP auth and plugin caches are runtime data and
are never linked or packaged.

Add the harness packages with the tool's own installer:

```sh
curl -fsSL https://pi.dev/install.sh | sh     # Pi
npm install -g opencode                        # OpenCode
```

Aven is the task queue:

```sh
curl -fsSL https://raw.githubusercontent.com/raine/aven/main/scripts/install | bash
aven doctor
```

## Install with Nix

```sh
nix run github:atalariq/agents.fn#pi -- --version
nix run github:atalariq/agents.fn#opencode -- --version
nix run github:atalariq/agents.fn#aven -- --version
nix run github:atalariq/agents.fn#herdr
```

| Output | What it is |
|---|---|
| `pi`, `opencode`, `codex`, `claude` | harness binaries from the pinned nixpkgs |
| `rtk`, `codegraph`, `agent-browser` | workflow CLIs from the pinned nixpkgs |
| `tirith` | the shell guard the Pi hook calls |
| `aven` | the local task queue, from the `raine/aven` release binary on Linux |
| `herdr` | terminal multiplexer with a bundled default config |
| `config` | the tracked config tree, for a host that wants the store copy |
| `agents-doctor` | read-only check of the installed workflow |

The flake has one input, `nixpkgs`. Aven is the only package that is not in
nixpkgs, so it has a local recipe in `packages/aven.nix`.

Herdr uses `HERDR_CONFIG_PATH` when set, then an existing
`$XDG_CONFIG_HOME/herdr/config.toml` (normally `~/.config/herdr/config.toml`),
then the bundled [config](config/herdr/config.toml). The bundled config
uses the terminal palette and skips onboarding. It is read-only; copy it
to your own config directory to edit it or use Herdr's settings UI.
The launcher does not start Pi or install integrations.

Press `Ctrl+b`, release it, then use:

| Move between | Keys after the prefix |
|---|---|
| Panes | Arrow keys or `h/j/k/l` |
| Tabs | `Shift+Left/Right` or `p/n`; `1–9` jumps to a tab |
| Workspaces | `Shift+Up/Down`; `Shift+1–9` jumps to a workspace |
| Agents | `Shift+a` / `a` for previous / next; `Alt+1–9` jumps to an agent |

Use the cycling keys if your terminal does not report modified digits.

## Skills

Every skill follows the open Agent Skills format. Pick the door your host
offers:

| Host | How it gets the skills |
|---|---|
| Pi, OpenCode, Codex, Cursor, and 70 more | `npx skills add atalariq/agents.fn` |
| Claude Code | `/plugin install atalariq-agent-skills --marketplace atalariq/agents.fn` |
| claude.ai, ChatGPT, Gemini Apps | upload one `dist/skills/<slug>.zip` per skill |

```sh
python3 scripts/build-skill-bundles.py
```

The archives are build output; `dist/` stays out of Git.

## Layout

```text
config/agents/GLOBAL.md   shared working rules, every harness
config/pi/                Pi settings, agents, extensions, themes
config/opencode/          OpenCode config and plugins
config/claude/            Claude Code settings
config/codex/             Codex settings
config/tirith/            shell guard policy
link-manifest.tsv                 source -> $HOME map
scripts/link.sh                   symlink installer with dry-run and undo
packages/aven.nix                 Aven package recipe
skills/                           shared skill library
docs/                             workflow documentation
```

## Commands

```sh
just link          # link config into $HOME
just unlink        # remove only the links this map owns
just test          # installer contract tests
just ci            # skills, bundles, flake, format, public guard
just doctor        # installed workflow state
```

## Acknowledgements

`skills/write/prose-id` is derived from [bahasa-skills](https://github.com/alvinindra/bahasa-skills)
by Alvin Indra, MIT licensed. The license text ships with the skill at
`skills/write/prose-id/LICENSE`. Its rule set and its `periksa.py` checker are
his work; this repository only reorganised the files, kept the research
protocol and report as references, and made four behaviour-preserving edits to
the checker: two set literals, one list comprehension, and one error path.

`skills/write/eli5` is derived from [DreambigOu/ELI5](https://github.com/DreambigOu/ELI5),
MIT licensed; the license ships at `skills/write/eli5/LICENSE`. The body is
upstream text and only the description was rewritten.

`skills/write/summarize` is derived from
[sgharlow/claude-code-recipes](https://github.com/sgharlow/claude-code-recipes),
which is **not** MIT. It carries its own terms: use, modification and
commercial application are allowed, while resale, removing attribution, and
shipping it as a competing product for sale are not. Those terms ship at
`skills/write/summarize/LICENSE.md` and are reproduced from the upstream
license, which asks for credit under the collection's title,
"Top 100 Claude Code Recipes for Knowledge Workers". The MIT license at the root
of this repository does not cover that directory. See
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

`skills/write/to-wa` was written here from a prompt drafted with Gemini, and
is covered by this repository's MIT license.

`skills/write/technical-writing` is reorganised from the `technical-writing`
skill in [pstack-claude](https://github.com/michael-denyer/pstack-claude) by
Lauren Tan and Michael Denyer, MIT, whose license ships beside it. It rests on
four layers that are other people's work: Diátaxis by Daniele Procida, the
Google developer documentation style guide, ASD-STE100 Simplified Technical
English, and Global English. No rule text is copied from those sources.

`skills/deliver/design-ui` is reorganised from
[craft](https://github.com/diego3g/craft) by Diego Fernandes, MIT, whose license
ships beside it. It keeps that project's `DESIGN.md` contract, its states-first
order, and its rule that a stop is never decided for the person.

`skills/plan/orchestrate` takes two rules from
[supermatt](https://github.com/svyatov/supermatt) by svyatov, MIT: a lane that did
not touch a check keeps its earlier result, and an unavailable check is a coverage
gap rather than not-applicable.

The skill format, the progressive-disclosure layout and the description
testing method follow the [Agent Skills specification](https://agentskills.io).

Design references that were read and not installed:
[socratui](https://github.com/nodo-labs-uk/socratui),
[learnharness](https://github.com/amosblomqvist/learnharness),
[learn](https://github.com/amosblomqvist/learn),
[brain-brew](https://github.com/jeprecated/brain-brew), and the
[Elephant-Goldfish Model](https://egm.dev/), whose draft-and-fresh-review split
shapes how `review-plan` gets used.

## License

MIT. See [LICENSE](LICENSE).
