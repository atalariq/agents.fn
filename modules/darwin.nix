# nix-darwin module for agents.fn: Hjem user layer, xmsg LaunchAgent, and mutable harness sync.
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

    system.activationScripts.postActivation.text =
      lib.mkIf
        (cfg.syncMutableConfigs.enable && (cfg.harnesses.claude.enable || cfg.harnesses.codex.enable))
        (
          lib.mkAfter ''
            if [ -d ${lib.escapeShellArg cfg.homeDirectory} ]; then
              /usr/bin/sudo -u ${lib.escapeShellArg cfg.user} -H ${lib.escapeShellArgs spec.syncArgs}
            fi
          ''
        );

    launchd.user.agents.xmsg =
      lib.mkIf (spec.xmsgEnabled && cfg.tools.xmsg.service.enable && spec.xmsgPkg != null)
        {
          serviceConfig = {
            ProgramArguments = spec.xmsgServeArgs;
            RunAtLoad = true;
            KeepAlive = {
              Crashed = true;
            };
            StandardOutPath = "${cfg.homeDirectory}/Library/Logs/xmsg.log";
            StandardErrorPath = "${cfg.homeDirectory}/Library/Logs/xmsg.err.log";
          };
        };

    launchd.user.agents.agent-retry =
      lib.mkIf
        (cfg.tools.agentRetry.enable && cfg.tools.agentRetry.service.enable && spec.agentRetryPkg != null)
        {
          serviceConfig = {
            ProgramArguments = [
              "${spec.agentRetryPkg}/bin/agent-retry"
              "serve"
            ];
            RunAtLoad = true;
            KeepAlive = {
              Crashed = true;
            };
            StandardOutPath = "${cfg.homeDirectory}/Library/Logs/agent-retry.log";
            StandardErrorPath = "${cfg.homeDirectory}/Library/Logs/agent-retry.err.log";
          };
        };
  };
}
