{
  config,
  agentsNixInputs,
  pkgs,
  lib,
  ...
}:
let
  # Claude reads user MCP servers from ~/.claude.json, which also holds OAuth
  # and account state. Keep that file native and pass a separate server file
  # on the command line instead.
  claudeMcp = toString (./config/claude/mcp.json);
in
{

  options.agentsNix.claude.enable = lib.mkEnableOption "claude configuration";

  config = lib.mkIf config.agentsNix.claude.enable {

    home.packages = [
      agentsNixInputs.llm-agents.packages.${pkgs.stdenv.hostPlatform.system}.claude-code
    ];
    # Claude reads ~/.claude/CLAUDE.md as its user-level instruction file.
    home.file.".claude/CLAUDE.md".text =
      builtins.readFile ./config/agents/GLOBAL.md + "\n" + builtins.readFile ./config/claude/CLAUDE.md;

    home.file.".local/bin/claude" = lib.mkIf config.agentsNix.secretspec.enable {
      source = import ../lib/agent-wrapper.nix {
        inherit pkgs lib;
        manifest = "${config.xdg.configHome}/agents/secretspec.toml";
        package = agentsNixInputs.llm-agents.packages.${pkgs.stdenv.hostPlatform.system}.claude-code;
        name = "claude";
        extraArgs = [
          "--mcp-config"
          claudeMcp
        ];
      };
    };
  };
}
