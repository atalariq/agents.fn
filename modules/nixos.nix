# NixOS module for agents.fn: Hjem user layer, xmsg systemd user service, and mutable harness sync.
{
  self,
  xmsg,
}:
{
  config,
  lib,
  pkgs,
  ...
}:
let
  common = import ./common.nix { inherit self xmsg; };
  cfg = config.programs.agents-fn;
  spec = common.mkSpec { inherit lib pkgs cfg; };
in
{
  imports = [ (import ./hjem.nix { inherit self xmsg; }) ];

  config = lib.mkIf cfg.enable {
    programs.agents-fn.syncMutableConfigs.enable = lib.mkDefault true;

    system.userActivationScripts =
      lib.mkIf
        (cfg.syncMutableConfigs.enable && (cfg.harnesses.claude.enable || cfg.harnesses.codex.enable))
        {
          agentsHarnessSync.text = ''
            if [ "$HOME" = "${cfg.homeDirectory}" ]; then
              ${lib.escapeShellArgs spec.syncArgs}
            fi
          '';
        };

    systemd.user.services.xmsg =
      lib.mkIf (spec.xmsgEnabled && cfg.tools.xmsg.service.enable && spec.xmsgPkg != null)
        {
          description = "Local agent messaging";
          wantedBy = [ "default.target" ];
          path = [
            spec.xmsgPkg
          ]
          ++ lib.optional (cfg.harnesses.agy.enable && spec.agyPkg != null) spec.agyPkg
          ++ lib.optional (cfg.harnesses.codex.enable && spec.codexPkg != null) spec.codexPkg;
          unitConfig.ConditionUser = cfg.user;
          serviceConfig = {
            ExecStart = lib.escapeShellArgs spec.xmsgServeArgs;
            Restart = "on-failure";
            RestartSec = "10s";
            UnsetEnvironment = [
              "XMSG_LISTEN"
              "XMSG_ENROLL_LISTEN"
            ]
            ++ lib.optional (!spec.fedEnabled) "XMSG_FED_LISTEN";
          };
        };
  };
}
