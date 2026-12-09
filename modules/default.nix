# The `dotfiles.programs.agentic` group kernel: installs the core toolset
# directly and imports every client/helper module from this directory.
#
# The split is deliberate, and it is what makes a new host cheap:
#
#   general (this file, `core.enable`)
#     Packages and harness-neutral data every agent host wants: the task tools,
#     and the worker registry at ~/.config/agents/workers.
#
#   per device (one module per client: opencode, codex, claude,
#                antigravity, pi, agent-browser)
#     Installed harnesses, their writable profiles, and their model defaults.
#     A host enables exactly the clients it runs; nothing else changes.
#
# Skills and the global instruction file are OpenCode-format, so they live with
# the opencode module rather than here.
#
# The core tools below are the floor for any host running agents and are atomic
# by design; extract one into its own module only if it ever needs a separate
# switch. Client subscriptions and credential-bearing tools stay individual
# opt-ins. README.md beside this file documents the namespace.
{
  config,
  agentsNixInputs,
  lib,
  pkgs,
  ...
}:
let
  cfg = config.agentsNix;
  agentPackages = agentsNixInputs.llm-agents.packages.${pkgs.stdenv.hostPlatform.system};
  isDarwin = pkgs.stdenv.hostPlatform.isDarwin;
  isLinux = pkgs.stdenv.hostPlatform.isLinux;
  # Snapshot runs from the shell as well as activation, so the TOML writer and
  # the repository paths travel with the command instead of depending on the
  # ambient python3.
  agentsSnapshot = import ../lib/home-manager/agents-snapshot.nix {
    inherit pkgs lib;
    root = toString ../.;
    skillsPath = toString ../skills;
    piPackage = "${config.home.homeDirectory}/.pi/packages/dotfiles";
    script = ../scripts/snapshot.py;
  };
in
{
  imports = (
    import ../lib/import-category.nix {
      inherit lib;
      dir = ./.;
    }
  );

  options.agentsNix = {
    core.enable = lib.mkEnableOption "the agentic core toolset (rtk, tirith, CodeGraph, Tokscale)";
    aven.enable = lib.mkEnableOption "the personal Aven CLI without MCP registration";
  };

  config = lib.mkIf cfg.core.enable {
    home.packages = [
      agentPackages.codegraph
      agentPackages.rtk
      agentPackages.tokscale
      # Lens resolves language servers from PATH first. Its managed download of
      # marksman aborts on NixOS because that .NET build cannot find ICU, so the
      # nixpkgs build must win the lookup.
      pkgs.marksman
      pkgs.tirith
      pkgs.mcp-nixos
      agentsSnapshot
      # The doctor travels with the toolkit so it works as a plain command, not
      # only through the repository's Justfile.
      (pkgs.writeShellScriptBin "agents-doctor" (builtins.readFile ../scripts/agents-doctor.sh))
    ]
    ++ lib.optional cfg.aven.enable agentPackages.aven;

    home.sessionVariables = {
      # Config already disables telemetry; the variable blocks it even if a
      # runtime edit enables it again.
      RTK_TELEMETRY_DISABLED = "1";
    };

    xdg.configFile = {
      # RTK owns writable state; Linux gets the whole settings dir, while
      "rtk" = lib.mkIf isLinux {
        source = ./config/rtk;
      };
      # Tirith reads user policy from the platform config directory. The old
      # ~/.tirith path was only a walk-up convention, so global policy was
      # never found outside a matching project tree.
      "tirith/policy.yaml".source = ./config/tirith/policy.yaml;
      "tirith/gateway.yaml".source = ./config/tirith/gateway.yaml;
      # Worker registry: harness-neutral, read by whichever agent is routing.
      # It belongs to the shared floor, not to any one client module.
      "agents/workers".source = ./workers;
    };

    home.file = {
      # RTK uses the native macOS directory for both config and writable
      # tracking. Link individual settings, leaving its database and recall
      # files writable.
      "Library/Application Support/rtk/config.toml" = lib.mkIf isDarwin {
        source = ./config/rtk/config.toml;
      };
      "Library/Application Support/rtk/filters.toml" = lib.mkIf isDarwin {
        source = ./config/rtk/filters.toml;
      };
    };
  };
}
