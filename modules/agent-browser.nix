{
  config,
  agentsNixInputs,
  lib,
  pkgs,
  ...
}:
let
  cfg = config.agentsNix.agent-browser;
  package = agentsNixInputs.llm-agents.packages.${pkgs.stdenv.hostPlatform.system}.agent-browser;
in
{
  options.agentsNix.agent-browser = {
    enable = lib.mkEnableOption "agent-browser";
    executablePath = lib.mkOption {
      type = lib.types.nullOr lib.types.str;
      default = null;
      description = ''
        Browser executable to pass with --executable-path. The upstream wrapper
        pins its bundled Chromium; set this to use a system browser instead.
        A private host can point it at its own browser package.
      '';
    };
  };

  config = lib.mkIf cfg.enable {
    home.packages = [ package ];

    # The CLI flag takes precedence over the wrapper environment.
    home.file.".local/bin/agent-browser" = lib.mkIf (cfg.executablePath != null) {
      source = pkgs.writeShellScript "agent-browser-system" ''
        exec ${package}/bin/agent-browser --executable-path ${cfg.executablePath} "$@"
      '';
    };
  };
}
