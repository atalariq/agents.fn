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

    systemd.user.paths.xmsg-federation =
      lib.mkIf
        (
          spec.fedEnabled
          && cfg.tools.xmsg.service.enable
          && spec.xmsgPkg != null
          && cfg.tools.xmsg.federation.peersFile != null
          && cfg.tools.xmsg.federation.certFile != null
        )
        {
          description = "Watch xmsg federation credentials for provisioning or peer updates";
          wantedBy = [ "default.target" ];
          unitConfig.ConditionUser = cfg.user;
          pathConfig = {
            PathChanged = [
              cfg.tools.xmsg.federation.peersFile
              cfg.tools.xmsg.federation.certFile
            ];
            Unit = "xmsg-federation-reload.service";
          };
        };

    systemd.user.services.xmsg-federation-reload =
      lib.mkIf
        (
          spec.fedEnabled
          && cfg.tools.xmsg.service.enable
          && spec.xmsgPkg != null
          && cfg.tools.xmsg.federation.peersFile != null
          && cfg.tools.xmsg.federation.certFile != null
        )
        {
          description = "Reload xmsg after federation credentials change";
          unitConfig.ConditionUser = cfg.user;
          serviceConfig = {
            Type = "oneshot";
            ExecStart = "${pkgs.systemd}/bin/systemctl --user try-restart xmsg.service";
          };
        };

    systemd.user.services.agent-retry =
      lib.mkIf
        (cfg.tools.agentRetry.enable && cfg.tools.agentRetry.service.enable && spec.agentRetryPkg != null)
        {
          description = "Resume live agent sessions after quota resets";
          wantedBy = [ "default.target" ];
          after = lib.optional (spec.xmsgEnabled && cfg.tools.xmsg.service.enable) "xmsg.service";
          wants = lib.optional (spec.xmsgEnabled && cfg.tools.xmsg.service.enable) "xmsg.service";
          unitConfig.ConditionUser = cfg.user;
          serviceConfig = {
            ExecStart = "${spec.agentRetryPkg}/bin/agent-retry serve";
            Restart = "on-failure";
            RestartSec = "15s";
            UMask = "0077";
            NoNewPrivileges = true;
            PrivateTmp = true;
          };
        };
  };
}
