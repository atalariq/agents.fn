{
  config,
  agentsNixInputs,
  pkgs,
  lib,
  ...
}:
{

  options.agentsNix.codex.enable = lib.mkEnableOption "codex configuration";

  config = lib.mkIf config.agentsNix.codex.enable {

    home.packages = [ agentsNixInputs.llm-agents.packages.${pkgs.stdenv.hostPlatform.system}.codex ];
    # Codex reads $CODEX_HOME/AGENTS.md, defaulting to ~/.codex. It is unset
    # here, so write the default path rather than the XDG config directory.
    home.file.".codex/AGENTS.md".text =
      builtins.readFile ./config/agents/GLOBAL.md + "\n" + builtins.readFile ./config/codex/AGENTS.md;

    home.file.".local/bin/codex" = lib.mkIf config.agentsNix.secretspec.enable {
      source = import ../lib/agent-wrapper.nix {
        inherit pkgs lib;
        manifest = "${config.xdg.configHome}/agents/secretspec.toml";
        package = agentsNixInputs.llm-agents.packages.${pkgs.stdenv.hostPlatform.system}.codex;
        name = "codex";
      };
    };
  };
}
