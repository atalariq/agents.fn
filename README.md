# agents.nix

Agent harnesses, MCP servers, skills and workflow documentation for the
`atalariq` machines. Pi is the primary harness; Claude Code, Codex, Antigravity
and OpenCode are supported as compatibility paths.

## Use it

```nix
{
  inputs.agents-nix.url = "github:atalariq/agents.nix";

  imports = [ inputs.agents-nix.homeManagerModules.default ];
  agentsNix = {
    core.enable = true;   # CodeGraph, RTK, Tirith and the worker registry
    secretSpec.enable = true;
    pi.enable = true;
    opencode.enable = true;
  };
}
```

Standalone Pi:

```sh
nix run github:atalariq/agents.nix#pi -- --version
```

Claude Code reads the same skills from the marketplace declared in
`.claude-plugin/marketplace.json`:

```sh
claude plugin install agents-nix --marketplace atalariq/agents.nix
```

## Binary cache

Harness packages come from
[llm-agents.nix](https://github.com/numtide/llm-agents.nix). The flake declares
the caches in `nixConfig`:

- `https://cache.nixos.org`
- `https://nix-community.cachix.org`
- `https://cache.numtide.com` with `niks3.numtide.com-1:…`

A host that does not accept flake config must pass `--accept-flake-config` or
add those substituters itself.

## What is here

| Area | Contents |
|---|---|
| `modules/` | Home Manager modules for the core tools and each harness |
| `modules/config/` | MCP maps, harness settings, Tirith/RTK policies, the SecretSpec manifest |
| `skills/` | Shared agent skills (Pi loads them as a package) |
| `modules/workers/` | Worker registry contract |
| `lib/` | Category import helper and the harness launcher |
| `scripts/check-public.sh` | Forbidden-path/string and secret guard |

## Credentials

`modules/config/secretspec/secretspec.toml` declares names and scopes only. It
contains no values; values live in the owner's provider (Bitwarden) or in SOPS
for headless services. Harness logins that use OAuth stay native to each tool.

## Skills

`skills/` is grouped by use case, and the group is only for
navigation. Pi selects a skill by its slug, not by its folder.

| Group | Skills |
|---|---|
| `discover/` | `ideation`, `decide`, `research`, `source-audit`, `triage` |
| `plan/` | `grilling`, `pre-mortem`, `architect`, `writing-plans`, `review-plan`, `to-spec`, `to-tickets` |
| `deliver/` | `implement`, `tdd`, `diagnose`, `deslop`, `verify`, `review-diff`, `make-pr-easy-to-review` |
| `release/` | `ship` |
| `handoff/` | `handoff-read`, `handoff-write`, `retro` |
| `study/` | `learn`, `anki`, `placement`, `teach`, `quiz`, `teach-back`, `feynman`, `learning-evidence`, `spaced-review`, `card-candidate`, `card-formulate`, `card-approve`, `card-import` |
| `write/` | `writing-skills`, `prose` |

The usual path is `ideation`/`decide`, then `grilling` when a decision is still
open, then `writing-plans`, then `implement` and `verify`, then `review-diff`.
`handoff-write` closes a session that stops early. `to-spec` and `to-tickets`
are for a team or a change with several writers. `modules/skills-archive/`
holds retired skills; nothing there is installed.

`agentsNix.skills.enable` installs the same tree into `~/.agents/skills`
(OpenCode, Codex), `~/.claude/skills` when Claude is enabled, and
`~/.gemini/config/skills` when Antigravity is enabled. Manual-only skills are
not installed for Antigravity and carry `agents/openai.yaml` for Codex.
`scripts/check-skills.py` validates names, descriptions and that policy file.

## Documentation

The index is [docs/how-to.md](docs/how-to.md). The tutorial carries one small
change end to end, the reference lists the skill categories and the routing
rules, and the explanation records why the workflow stops and the single
frontier stage exist. The repository is the single source; there is no Wiki to keep in sync.

## License

MIT.
