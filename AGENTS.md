# AGENTS.md

Public agent toolkit: shared working rules, harness config, skills, and the
small pinned package set the workflow uses. Host-specific paths, secrets, and
task queues live outside this repository.

Read `config/agents/GLOBAL.md` first if it is not already in context.
This file adds repository facts; it does not repeat the shared floor.

## Behavior and tone

- Match the language of the person you are talking to. Keep code, comments,
  commit messages, and docs in English.
- No praise, no lecturing, no basic Nix explanations. State facts, diffs, and
  blockers plainly.
- Never invent a module path, option name, package name, or version. Read the
  file or run the command that proves it.
- If a requirement is ambiguous or needs an architectural choice, stop and ask
  one short question. Routine config stays simple: no framework, dispatcher, or
  registry.

## Workflow

1. **Locate and read.** Find the target files and read them before proposing or
   editing. For skill work, read the skill and `docs/reference.md`.
2. **Stage new files immediately.** Git flakes ignore untracked files. After
   creating a file, run `git add -N <path>` before any `nix` command.
3. **Check as you go.** Run `python3 scripts/check-skills.py` after skill
   edits. Run the format check below after Nix edits. Do
   not wait until the end to find a syntax error.
4. **Shell split.** Commands you run use bash. Commands you print for the
   maintainer use fish syntax.

## Commands

```sh
python3 scripts/check-skills.py      # skill frontmatter and policy
./scripts/check-public.sh            # forbidden paths, private data, secrets
nix flake check --no-build --all-systems --quiet
git ls-files -z -- flake.nix 'modules/*.nix' 'packages/*.nix' 'config/*.nix' | xargs -0 nix fmt --quiet -- --check
nix run .#pi -- --version            # standalone Pi
nix flake check                      # builds and runs the profile tests
```

## Where to edit

| Path | Holds | Rule |
| --- | --- | --- |
| `config/agents/GLOBAL.md` | shared rules for every harness | Keep it path-free and tool-free |
| `config/<harness>/` | adapter instructions and settings | Harness-specific behavior only |
| `config/pi/` | Pi package list, settings, agents, extensions | One package per function; pin versions |
| `packages/` | Linux binary recipes and Pi launcher | Pin version, official release asset and per-architecture hash; never compile an upstream binary |
| `skills/<group>/<slug>/` | shared skill library | Slug matches the directory; run the skill check |
| `docs/` | workflow docs | Start at `docs/how-to.md` |

Host path wiring belongs to the host's own configuration. `nix run .#pi` seeds
a standalone profile from the packaged defaults. Harnesses and workflow tools
use the pinned official Linux releases in `packages/`. Do not hand-copy a
runtime profile into this repository.

## Facts that bite

- **Pi has no Plan mode.** Use `grilling` for open decisions and
  `writing-plans` for the one plan. OpenCode keeps its own Plan agent; the
  workflow does not depend on it.
- **One package per function.** Bifrost routes models; the native browser
  extension replaces the browser MCP server in Pi. Do not leave two tools
  active for the same job.
- **Pinned packages.** A package without a version is not reproducible. Check
  the published Pi peer range before adding one.
- **Portable stays portable.** Fix host behavior in host config, not with a new
  runtime package. Do not add a platform-specific dependency to a shared
  runtime such as `packages/pi-runtime.nix` when a host setting solves it; a
  terminal option like `window_alert_on_bell no` belongs in the host dotfiles.
- **Secrets stay out.** Never put a token, a private path, or a session log in
  the repository or an archive. Auth, sessions and MCP auth are runtime data.
- **Handoff briefs stay local.** The project's private handoff location is
  `.local/handoff/<slug>.md`; `.local/` is gitignored, so never commit or
  publish a brief. Use a task note when a person or another machine needs the
  handoff.
- **Skills are installed flat.** The group folder is for navigation; the slug
  is what every harness sees. Renaming a folder without the slug breaks
  installers and links.

## Before handoff

Run the checks that cover the change:

1. `just test` for the installer, bundle, path, proof-runner and tooling
   contracts.
2. `python3 scripts/check-skills.py` for skill changes.
3. `./scripts/check-public.sh` for any doc or config change.
4. `nix flake check --no-build` and the format check for Nix changes.

Report changed paths, the checks and their result, what is still open, and the
next maintainer command in fish syntax. If a check cannot run, name the
blocker. Pushing, activation, deploy, and secret changes stay with the
maintainer.

<!-- CODEGRAPH_START -->
## CodeGraph

In repositories indexed by CodeGraph (a `.codegraph/` directory exists at the repo root), reach for it BEFORE grep/find or reading files when you need to understand or locate code:

- **MCP tool** (when available): `codegraph_codegraph_explore` answers most code questions in one call — the relevant symbols' verbatim source plus the call paths between them, including dynamic-dispatch hops grep can't follow. Name a file or symbol in the query to read its current line-numbered source. If it's listed but deferred, load it by name via tool search.
- **Shell** (always works): `codegraph explore "<symbol names or question>"` prints the same output.

If there is no `.codegraph/` directory, skip CodeGraph entirely — indexing is the user's decision.

OpenCode puts the MCP server's key in front of each tool's name, so it lists this tool as `codegraph_codegraph_explore` where other agents list `codegraph_explore`; if the server is registered under another key, that key replaces the first `codegraph_`.
<!-- CODEGRAPH_END -->
