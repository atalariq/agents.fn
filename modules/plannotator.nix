# Plannotator: a TUI for reviewing and annotating a plan before work starts.
#
# It comes from llm-agents.nix, so the version tracks the same pin as the other
# agent tooling instead of a separate release download.
{
  config,
  agentsNixInputs,
  lib,
  pkgs,
  ...
}:
let
  cfg = config.agentsNix.plannotator;
in
{
  options.agentsNix.plannotator.enable = lib.mkEnableOption "the plannotator TUI";

  config = lib.mkIf cfg.enable {
    home.packages = [
      agentsNixInputs.llm-agents.packages.${pkgs.stdenv.hostPlatform.system}.plannotator-tui
    ];
  };
}
