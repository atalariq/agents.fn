# Native profile seeding, not a bundle.
#
# Agent configuration is user-owned once a profile exists. This module keeps
# the one file that is still a starter template: the OpenCode composer
# defaults, seeded only when the destination is absent.
{
  config,
  lib,
  pkgs,
  ...
}:
let
  programs = config.agentsNix;
  profiles = lib.filter (profile: profile.enable) [
    {
      enable = programs.opencode.enable;
      template = "opencode-cli.json";
      target = "${config.xdg.configHome}/opencode/cli.json";
    }
  ];
in
{
  # Home Manager's native activation DAG is sufficient; no startup wrapper,
  # profile reconciler, credential loader, or background service is needed.
  config.home.activation.seedAgentProfiles = lib.hm.dag.entryAfter [ "linkGeneration" ] (
    lib.concatMapStringsSep "\n" (
      profile:
      let
        target = lib.escapeShellArg profile.target;
        parent = lib.escapeShellArg (builtins.dirOf profile.target);
        source = lib.escapeShellArg (
          toString config.xdg.configFile."dotfiles/templates/${profile.template}".source
        );
      in
      ''
        if [[ ! -e ${target} && ! -L ${target} ]]; then
          run mkdir -p ${parent}
          (
            umask 077
            seed_tmp=$(run ${pkgs.coreutils}/bin/mktemp ${parent}/.dotfiles-seed.XXXXXX)
            trap 'run rm -f -- "$seed_tmp"' EXIT
            run ${pkgs.coreutils}/bin/cp --no-preserve=mode ${source} "$seed_tmp"
            # Publish a complete copy atomically. A concurrent activation
            # may already have created the destination; never replace it.
            run ${pkgs.coreutils}/bin/ln -T -- "$seed_tmp" ${target} || [[ -e ${target} || -L ${target} ]]
          )
        fi
      ''
    ) profiles
  );
}
