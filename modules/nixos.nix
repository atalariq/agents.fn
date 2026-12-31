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
  fed = cfg.tools.xmsg.federation;
  xmsgService = spec.xmsgEnabled && cfg.tools.xmsg.service.enable && spec.xmsgPkg != null;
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

    systemd.user.services.xmsg = lib.mkIf xmsgService {
      description = "Local agent messaging";
      wantedBy = [ "default.target" ];
      path = [
        spec.xmsgPkg
      ]
      ++ lib.optional (cfg.harnesses.agy.enable && spec.agyPkg != null) spec.agyPkg
      ++ lib.optional (cfg.harnesses.codex.enable && spec.codexPkg != null) spec.codexPkg;
      environment.TMPDIR = "%t/xmsg-tmp";
      unitConfig.ConditionUser = cfg.user;
      serviceConfig = {
        ExecStart = lib.escapeShellArgs spec.xmsgServeArgs;
        Restart = "on-failure";
        RestartSec = "10s";
        UMask = "0077";
        NoNewPrivileges = true;
        # PrivateTmp would give xmsg its own user namespace, and it could then
        # no longer read the /proc entries that identify an Antigravity session.
        PrivateTmp = false;
        RuntimeDirectory = "xmsg-tmp";
        RuntimeDirectoryMode = "0700";
        UnsetEnvironment = [
          "XMSG_LISTEN"
          "XMSG_ENROLL_LISTEN"
        ]
        ++ lib.optional (!spec.fedEnabled || spec.fedDynamic) "XMSG_FED_LISTEN";
      };
    };

    systemd.user.paths.xmsg-federation = lib.mkIf (xmsgService && spec.fedEnabled) {
      description = "Watch xmsg federation credentials for provisioning or peer updates";
      wantedBy = [ "default.target" ];
      unitConfig.ConditionUser = cfg.user;
      pathConfig = {
        PathChanged = [
          fed.peersFile
          fed.certFile
          fed.keyFile
        ];
        Unit = "xmsg-federation-reload.service";
      };
    };

    systemd.user.services.xmsg-federation-reload = lib.mkIf (xmsgService && spec.fedEnabled) {
      description = "Restart xmsg after federation credentials change";
      unitConfig.ConditionUser = cfg.user;
      serviceConfig = {
        Type = "oneshot";
        NoNewPrivileges = true;
        ExecStart = "${pkgs.systemd}/bin/systemctl --user try-restart xmsg.service";
      };
    };

    # Tailscale can come up long after login, and nothing in the user manager
    # reports that, so a local-only bus is retried on a timer.
    systemd.user.timers.xmsg-federation-promote = lib.mkIf (xmsgService && spec.fedDynamic) {
      description = "Retry xmsg federation until Tailscale is online";
      wantedBy = [ "timers.target" ];
      unitConfig.ConditionUser = cfg.user;
      timerConfig = {
        OnStartupSec = "30s";
        OnUnitActiveSec = "1min";
        AccuracySec = "5s";
      };
    };

    systemd.user.services.xmsg-federation-promote = lib.mkIf (xmsgService && spec.fedDynamic) {
      description = "Move a local-only xmsg to federation when it is ready";
      unitConfig.ConditionUser = cfg.user;
      serviceConfig = {
        Type = "oneshot";
        NoNewPrivileges = true;
        ExecStart = lib.escapeShellArgs spec.xmsgPromoteArgs;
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
