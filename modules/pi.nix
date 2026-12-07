{
  config,
  agentsNixInputs,
  pkgs,
  lib,
  ...
}:
let
  package = agentsNixInputs.llm-agents.packages.${pkgs.stdenv.hostPlatform.system}.pi;
  # Tirith embeds its Pi adapter in the binary. The snapshot is the v0.5.0
  # adapter with the binary path templated; regenerating from the binary is not
  # possible in the build sandbox (it refuses a non-root-owned executable).
  # Refresh it when tirith is upgraded, then rebuild the guard.
  tirithPiGuard = pkgs.writeText "tirith-guard.ts" (
    builtins.replaceStrings [ "@TIRITH_BIN@" ] [ "${pkgs.tirith}/bin/tirith" ] (
      builtins.readFile ./config/tirith/pi-guard.ts
    )
  );
in
{
  options.agentsNix.pi = {
    enable = lib.mkEnableOption "pi configuration";

    # The mise shim on this machine recurses instead of failing, so the LSP
    # server never starts. Put the Nix build ahead of the shim for the launcher
    # only; the session shell keeps its own toolchain. The option reaches the
    # SecretSpec launcher, which is the only supported way to start Pi here; a
    # store binary does not get this PATH.
    rustAnalyzer.enable = lib.mkEnableOption "a Nix rust-analyzer on the Pi launcher PATH";
  };

  config = lib.mkIf config.agentsNix.pi.enable {
    home.packages = [ package ];

    # The package stays outside the store so Pi can load it after /reload.
    # extensions/, themes/, prompts/ and skills/ are declared by package.json.
    # The repository skill directory lives one level above this module, so
    # copy the package and point skills at the store tree explicitly instead
    # of preserving a relative symlink that would resolve against the store.
    home.file.".pi/packages/dotfiles".source = pkgs.runCommand "agents-pi-package" { } ''
      cp -r ${./config/pi} "$out"
      chmod -R u+w "$out"
      rm -f "$out/skills"
      ln -s ${./skills} "$out/skills"
    '';
    # Agent types are read from the agent directory, not from a package
    # manifest, so link each reviewed role definition. Every file pins its own
    # model and tool allowlist; see docs/reference.md for the role table. A new
    # role needs one line here: home.file paths cannot be generated in the same
    # attribute set.
    home.file.".pi/agent/agents/reviewer.md".source = ./config/pi/agents/reviewer.md;
    home.file.".pi/agent/agents/scout.md".source = ./config/pi/agents/scout.md;
    home.file.".pi/agent/agents/implementer.md".source = ./config/pi/agents/implementer.md;
    # Core extensions are separate from the resource package: Pi auto-loads
    # files in this directory. RTK is rewrite-only; Tirith enforces blocks.
    home.file.".pi/agent/extensions/rtk.ts" = lib.mkIf config.agentsNix.core.enable {
      source = "${
        agentsNixInputs.llm-agents.packages.${pkgs.stdenv.hostPlatform.system}.rtk
      }/libexec/rtk/hooks/pi/rtk.ts";
    };
    home.file.".pi/agent/extensions/tirith-guard.ts" = lib.mkIf config.agentsNix.core.enable {
      source = tirithPiGuard;
    };

    home.file.".local/bin/pi" = lib.mkIf config.agentsNix.secretspec.enable {
      source = import ../lib/agent-wrapper.nix {
        inherit pkgs lib;
        manifest = "${config.xdg.configHome}/agents/secretspec.toml";
        inherit package;
        name = "pi";
        scope = "pi";
        pathPackages = lib.optionals config.agentsNix.pi.rustAnalyzer.enable [
          pkgs.rust-analyzer
        ];
        # One Tirith decision per tool call, and a checker that is missing,
        # late or unreadable allows the call with a stderr notice instead of
        # blocking on infrastructure. A verdict still blocks. Only this
        # process gets the switch; it is not exported to the session, so a
        # bare `pi` from the store keeps upstream's fail-closed default.
        extraEnv.TIRITH_FAIL_OPEN = "1";
      };
    };
  };
}
