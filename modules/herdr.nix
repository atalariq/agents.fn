# Herdr client: panes that survive a detach, shared by every agent host.
#
# The server-side configuration (sessions, machine list) stays in the platform
# repository; this module only installs the client so Pi hosts get it from the
# agent toolkit they already import.
{
  config,
  lib,
  pkgs,
  ...
}:
let
  cfg = config.agentsNix.herdr;
in
{
  options.agentsNix.herdr.enable = lib.mkEnableOption "the herdr agent multiplexer client";

  config = lib.mkIf cfg.enable {
    home.packages = [ pkgs.herdr ];
  };
}
