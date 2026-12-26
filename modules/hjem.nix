# Platform-neutral Hjem module for agents.fn.
# Links harness configs, skills, and selected packages without referencing NixOS or Darwin.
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
    ];

    hjem.users.${cfg.user} = {
      packages = spec.packages;
      files = spec.files;
    };
  };
}
