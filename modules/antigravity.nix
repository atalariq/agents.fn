# Google Antigravity CLI. It has no environment-variable indirection for MCP
# headers, so the context7 bearer token is written into the writable config by
# the wrapper at launch, from the SecretSpec environment. Capture strips the
# header, so the token never reaches the repository.
{
  config,
  agentsNixInputs,
  pkgs,
  lib,
  ...
}:
let
  cfg = config.agentsNix.antigravity;
  package = agentsNixInputs.llm-agents.packages.${pkgs.stdenv.hostPlatform.system}.antigravity-cli;
  skillsPath = toString (./skills);
  agentsSnapshot = import ../../../../lib/home-manager/agents-snapshot.nix {
    inherit pkgs lib;
    root = config.dotfiles.deployment.inventory;
    inherit skillsPath;
    piPackage = "${config.home.homeDirectory}/.pi/packages/dotfiles";
    script = ../../../../scripts/snapshot.py;
  };
  manifest = "${config.xdg.configHome}/agents/secretspec.toml";
in
{
  options.agentsNix.antigravity.enable = lib.mkEnableOption "Google Antigravity CLI and its MCP configuration";

  config = lib.mkIf cfg.enable {
    home.packages = [ package ];

    # User-level rules are cumulative with the repository's AGENTS.md files.
    home.file.".gemini/config/AGENTS.md".text =
      builtins.readFile ./config/agents/GLOBAL.md
      + "\n"
      + builtins.readFile ./config/antigravity/AGENTS.md;

    home.file.".local/bin/agy" = lib.mkIf config.agentsNix.secretspec.enable {
      source = pkgs.writeShellScript "agent-agy" ''
        set -eu
        export PATH=${
          lib.makeBinPath [
            pkgs.secretspec
            pkgs.bitwarden-cli
          ]
        }:$PATH
        exec ${pkgs.secretspec}/bin/secretspec --file ${lib.escapeShellArg manifest} --reason "agent launch" run --scope context7 -- \
          ${pkgs.bash}/bin/bash -c '
            # Antigravity only accepts a literal Authorization header, so the
            # token is written into its runtime config for the session. The
            # scope above limits what the launcher can read to CONTEXT7_API_KEY.
            ${agentsSnapshot}/bin/agents-snapshot inject antigravity --secret
            exec ${package}/bin/agy "$@"
          ' bash "$@"
      '';
    };
  };
}
