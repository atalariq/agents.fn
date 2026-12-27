# Platform-neutral Hjem module for agents.fn.
# Standalone Hjem owns Claude settings. Platform modules enable mutable sync on activation.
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
  options.programs.agents-fn = common.mkOptions { inherit lib pkgs cfg; };

  config = lib.mkIf cfg.enable {
    assertions = [
      {
        assertion = cfg.user != "";
        message = "programs.agents-fn.user must be set when programs.agents-fn.enable is true";
      }
      {
        assertion =
          !cfg.tools.xmsg.federation.enable
          || cfg.tools.xmsg.federation.listen != null
          || cfg.tools.xmsg.federation.tailscale.enable;
        message = "programs.agents-fn.tools.xmsg.federation requires either listen or tailscale.enable when federation is enabled";
      }
      {
        assertion = !cfg.tools.xmsg.federation.enable || cfg.tools.xmsg.federation.certFile != null;
        message = "programs.agents-fn.tools.xmsg.federation.certFile must be set when federation is enabled";
      }
      {
        assertion = !cfg.tools.xmsg.federation.enable || cfg.tools.xmsg.federation.keyFile != null;
        message = "programs.agents-fn.tools.xmsg.federation.keyFile must be set when federation is enabled";
      }
      {
        assertion = !cfg.tools.xmsg.federation.enable || cfg.tools.xmsg.federation.peersFile != null;
        message = "programs.agents-fn.tools.xmsg.federation.peersFile must be set when federation is enabled";
      }
    ];

    hjem.users.${cfg.user} = {
      packages = spec.packages;
      files = spec.files;
      environment.sessionVariables = lib.mkIf cfg.harnesses.claude.enable {
        DISABLE_AUTOUPDATER = "1";
      };
    };
  };
}
