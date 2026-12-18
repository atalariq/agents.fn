# agents.fn

Portable agent configuration: shared skills, harness settings, and the small
package set the workflow actually uses. Pi is the primary harness; OpenCode,
Codex, and Claude Code remain available. There is no Home Manager module and no
generic link manifest: Hjem declares the private host files, while the Pi
launcher seeds its standalone profile from packaged defaults.

For a short pitch to a team, [`docs/workflow-deck.typ`](docs/workflow-deck.typ)
is a Typst deck; compile it with a local `typst` install. Contribution rules
are in [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Prerequisites

- `bash` and `git` for the installer and its tests, `python3` for the
  maintenance scripts (`nix develop` or direnv provides it).
- Nix is optional: only the flake outputs need it.
- The Nix `pi` launcher bundles Node/npm so the harness can install its
  `npm:` extension packages without Node on the host PATH. A raw `pi-runtime`
  profile still relies on the host's Node/npm when reconciling packages.
- A project-local MCP server that needs `uvx` or `npx` uses the host runners.
  A project pin only applies when the harness inherits the project environment.

## Install without Nix

There is no bulk linker. Build the portable workflow archive and copy the
Pi resources into an agent directory:

```sh
./scripts/export-workflow.sh
mkdir -p ~/.pi/agent
tar -xzf dist/workflow.tar.gz -C "$HOME" --strip-components=1 workflow/pi
```

Review the defaults before copying; an existing settings file should be merged,
not overwritten. Auth, sessions, MCP auth, project trust and plugin caches are
runtime data and are never included. Native installs of the harnesses use their
own upstream installers.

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
nix run github:atalariq/agents.fn#herdr-core -- --version
nix run github:atalariq/agents.fn#herdr-app -- --version
```

| Output | What it is |
|---|---|
| `pi` | Pi 1.10.0 launcher with a separate standalone profile seeded from packaged defaults |
| `pi-runtime` | the raw Pi 1.10.0 binary with PATH tools, used for the daily profile |
| `opencode`, `codex`, `claude` | harness binaries from pinned official Linux releases |
| `rtk`, `codegraph`, `agent-browser` | workflow CLIs from pinned official Linux releases |
| `aven` | the local task queue, from the `raine/aven` release binary on Linux |
| `herdr-core` | persistent terminal and agent backend (`hc`), from the pinned official Linux release |
| `herdr-app` | desktop client for `herdr-core`, from the pinned official Linux release |
| `herdr-nvim`, `herdr-gitview`, `herdr-app-ssh-links`, `herdr-usage-limits` | Herdr app mods from pinned upstream releases |
| `config` | the tracked config tree, for a host that wants the store copy |
| `agents-doctor` | read-only check of the installed workflow |

The flake has one input, `nixpkgs`, for build tooling and helper packages. The
workflow tools have their own version, release URL and per-architecture hash in
`packages/`. They use upstream Linux binaries; Nix only patches dynamic loaders
and wraps runtime dependencies, never compiles a replacement binary.

Herdr runs as two programs. `herdr-core` (`hc`) keeps terminals alive and is the
`#herdr-core` output; `herdr-app` is the GPU desktop window and the `#herdr-app`
output. The flake no longer ships the terminal multiplexer (`herdr` TUI) or its
bundled `config/herdr/config.toml`; a host that still wants the TUI takes it from
nixpkgs directly.

`hc` reads `~/.config/herdr-core/config.toml`; the app keeps its own home at
`~/.config/herdr-app`. The app needs a desktop session and a working Vulkan
driver on Linux. Neither output starts Pi or installs agent integrations: the
app only shows Pi as working, blocked, or done once something reports state
through OSC 7501. Herdr mobile connects to `herdr-core` over SSH (or Tailscale)
from the phone, not to the TUI.

## Skills

Skills here are a set, not a shelf of independent plugins. Some skills hand off
to or name sibling skills, share this repository's workflow rules, or ship as a
package. A single-skill ZIP from `scripts/build-skill-bundles.py` only works
where it does not rely on a sibling; check its references before copying one
out.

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
packages/                 pinned Linux binary recipes and Pi launcher
skills/                           shared skill library
docs/                             workflow documentation
```

## Commands

```sh
just test          # configuration and skill checks
just ci            # skills, bundles, flake, format, public guard
just doctor        # installed workflow state
```

## Acknowledgements

`skills/writing/prose-id` is derived from [bahasa-skills](https://github.com/alvinindra/bahasa-skills)
by Alvin Indra, MIT licensed. The license text ships with the skill at
`skills/writing/prose-id/LICENSE`. Its rule set and its `periksa.py` checker are
his work; this repository only reorganised the files, kept the research
protocol and report as references, and made four behaviour-preserving edits to
the checker: two set literals, one list comprehension, and one error path.

`skills/writing/eli5` is derived from [DreambigOu/ELI5](https://github.com/DreambigOu/ELI5),
MIT licensed; the license ships at `skills/writing/eli5/LICENSE`. The body is
upstream text and only the description was rewritten.

`skills/writing/summarize` is derived from
[sgharlow/claude-code-recipes](https://github.com/sgharlow/claude-code-recipes),
which is **not** MIT. It carries its own terms: use, modification and
commercial application are allowed, while resale, removing attribution, and
shipping it as a competing product for sale are not. Those terms ship at
`skills/writing/summarize/LICENSE.md` and are reproduced from the upstream
license, which asks for credit under the collection's title,
"Top 100 Claude Code Recipes for Knowledge Workers". The MIT license at the root
of this repository does not cover that directory. See
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

`skills/writing/to-wa` was written here from a prompt drafted with Gemini, and
is covered by this repository's MIT license.

`skills/writing/technical-writing` is reorganised from the `technical-writing`
skill in [pstack-claude](https://github.com/michael-denyer/pstack-claude) by
Lauren Tan and Michael Denyer, MIT, whose license ships beside it. It rests on
four layers that are other people's work: Diátaxis by Daniele Procida, the
Google developer documentation style guide, ASD-STE100 Simplified Technical
English, and Global English. No rule text is copied from those sources.

`skills/design/design-ui` is reorganised from
[craft](https://github.com/diego3g/craft) by Diego Fernandes, MIT, whose license
ships beside it. It keeps that project's `DESIGN.md` contract, its states-first
order, and its rule that a stop is never decided for the person. Its references
fold rules from [ui-craft](https://github.com/educlopez/ui-craft),
[impeccable](https://github.com/pbakaus/impeccable),
[hallmark](https://github.com/Nutlope/hallmark),
[frontend-design](https://github.com/Ilm-Alan/frontend-design),
[components.build](https://github.com/vercel/components.build),
[ui-ux-pro-max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill),
[ibelick/skills](https://github.com/ibelick/skills),
[web-quality-skills](https://github.com/addyosmani/web-quality-skills),
[emilkowalski/skills](https://github.com/emilkowalski/skills) and
[design-motion-principles](https://github.com/kylezantos/design-motion-principles);
only the rules were rewritten here, and the licenses are listed in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

`skills/design/ux-design` is original here. Its UCD and Design Thinking frame
follows Korniawan Prabowo's PDPL guide (UGM Sekolah Vokasi); its research, IA
and wireframe rules synthesise ideas credited in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). No upstream skill text was copied.

`skills/writing/prose-id/references/ux-writing.md` folds additional accessibility,
error, success and empty-state rules from
[content-designer/ux-writing-skill](https://github.com/content-designer/ux-writing-skill)
by Christopher Greer, MIT.

`skills/writing/prose-id` juga memakai aturan umum dari
[humanizer-indonesia](https://github.com/adhiprib/humanizer-indonesia) oleh
Pribadi Mumpuni Adhi, [humanizer-id](https://github.com/apissaj/humanizer-id) oleh
Hafizh Muzani, dan [naskah-id](https://github.com/nothinx/naskah-id) oleh nothinx,
semuanya MIT: batas mode dan kontrak integritas, panduan prosa sehari-hari, serta
kerangka `voice-template-id.md` dan `voice-discovery.md` ditulis ulang di sini;
lihat [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

`skills/product/product-discovery` is original here. Its interview, validation,
synthesis and prioritization rules synthesise ideas from
[assimovt/productskills](https://github.com/assimovt/productskills),
[product-on-purpose/pm-skills](https://github.com/product-on-purpose/pm-skills)
and [cookiy-ai/user-research-skill](https://github.com/cookiy-ai/user-research-skill);
only the rules were rewritten, and the licenses are listed in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

`skills/workflow/orchestrate` takes two rules from
[supermatt](https://github.com/svyatov/supermatt) by svyatov, MIT: a lane that did
not touch a check keeps its earlier result, and an unavailable check is a coverage
gap rather than not-applicable.

`skills/workflow/herdr-core` is the upstream herdr-core skill from
[herdrdev/herdr-core](https://github.com/herdrdev/herdr-core), Apache-2.0; the
license ships beside it. It was copied without rule changes so Pi sessions can
operate `hc` terminals, templates and other machines.

`skills/engineering/implement` and `skills/engineering/review-diff` fold in rules from
[ponytail](https://github.com/DietrichGebert/ponytail) by DietrichGebert, MIT,
© 2026 DietrichGebert: the ordered reuse ladder, the `shortcut:` marker
convention, lean review findings, and the whole-repo audit path. Only those
rules and paths were rewritten here; its other skills, hooks, and plugin
packaging were not copied.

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
