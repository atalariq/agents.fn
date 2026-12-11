# User and session secrets for agent harnesses. Values live in Bitwarden;
# this module only installs the resolver, declares the manifest, and gives the
# shell one command to open the vault.
{
  config,
  pkgs,
  lib,
  ...
}:
let
  cfg = config.agentsNix.secretspec;
in
{
  options.agentsNix.secretspec.enable = lib.mkEnableOption "SecretSpec with the Bitwarden provider for agent secrets";

  config = lib.mkIf cfg.enable {
    home.packages = [
      pkgs.secretspec
      pkgs.bitwarden-cli
      # agents-unlock prefers this wrapper: the official CLI still gates
      # desktop biometric unlock behind a server-side feature flag.
      (pkgs.callPackage ../packages/bitwarden-cli-bio.nix { })
    ];

    # The user config holds defaults and provider aliases only. The manifest
    # declares keys; neither contains a value.
    programs.secretspec = {
      enable = true;
      settings = {
        defaults = {
          provider = "vault";
          profile = "default";
          providers = {
            vault = {
              uri = "bw://";
              # Bitwarden reads go to the network; the keyring cache keeps an
              # offline or locked vault from blocking every agent launch.
              cache = {
                provider = "local";
                max_age = "8h";
              };
            };
            local = "keyring://secretspec/cache/{project}/{profile}/{key}";
          };
        };
      };
    };

    xdg.configFile."agents/secretspec.toml".source = ./config/secretspec/secretspec.toml;
  };
}
