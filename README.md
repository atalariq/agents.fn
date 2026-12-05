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
    core.enable = true;   # Aven, CodeGraph, RTK, Tirith and the worker registry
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
| `modules/skills/` | Shared agent skills (Pi loads them as a package) |
| `modules/workers/` | Worker registry contract |
| `lib/` | Category import helper and the harness launcher |
| `scripts/check-public.sh` | Forbidden-path/string and secret guard |

## Credentials

`modules/config/secretspec/secretspec.toml` declares names and scopes only. It
contains no values; values live in the owner's provider (Bitwarden) or in SOPS
for headless services. Harness logins that use OAuth stay native to each tool.

## Skills status

The shared library currently ships the skills that existed in the old
`atalariq/skills` repository: `decide`, `grilling`, `pre-mortem`,
`source-audit`, `teach-me`, `quiz-me`, `flashcard-draft`, `session-save`,
`session-load`, `feynman`, `ideation`, `writing-skills`, plus `coordinator` and
`dispatch`. The full P0 taxonomy from the migration plan is still being written;
this repository does not claim those skills exist yet.

## License

MIT.
