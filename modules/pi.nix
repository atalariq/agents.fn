{
  config,
  agentsNixInputs,
  pkgs,
  lib,
  ...
}:
let
  agentPackages = agentsNixInputs.llm-agents.packages.${pkgs.stdenv.hostPlatform.system};
  package = agentPackages.pi;
  # Home Manager installs the same library into ~/.agents/skills, which Pi
  # discovers by itself. Declaring it in the package as well registers every
  # skill twice and keeps one with a collision warning, so the package only
  # carries skills when no shared install is active.
  skillsShared = config.agentsNix.skills.enable;
  packageManifest =
    if skillsShared then
      pkgs.runCommand "agents-pi-package.json" { nativeBuildInputs = [ pkgs.jq ]; } ''
        jq 'del(.pi.skills)' ${./config/pi/package.json} > $out
      ''
    else
      ./config/pi/package.json;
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
  };

  config = lib.mkIf config.agentsNix.pi.enable {
    home.packages = [ package ];

    home.file.".pi/packages/dotfiles".source = pkgs.runCommand "agents-pi-package" { } ''
      mkdir "$out"
      cp ${packageManifest} "$out/package.json"
      cp -r ${./config/pi/extensions} "$out/extensions"
      cp -r ${./config/pi/themes} "$out/themes"
      cp -r ${./config/pi/prompts} "$out/prompts"
      ${lib.optionalString (!skillsShared) ''ln -s ${../skills} "$out/skills"''}
    '';

    # Pi reads user instructions from the agent directory. Keep one source with
    # the other harnesses instead of a second copy.
    home.file.".pi/agent/AGENTS.md".text = builtins.readFile ./config/agents/GLOBAL.md;

    # Snippets are plain files the /snippet command lists at call time.
    home.file.".pi/agent/snippets".source = ./config/pi/snippets;

    # Core extensions are separate from the resource package: Pi auto-loads
    # files in this directory. RTK is rewrite-only; Tirith enforces blocks.
    # Link the pinned package's RTK hook directly so the hook and the binary
    # always match.
    home.file.".pi/agent/extensions/rtk.ts" = lib.mkIf config.agentsNix.core.enable {
      source = "${agentPackages.rtk}/libexec/rtk/hooks/pi/rtk.ts";
    };
    home.file.".pi/agent/extensions/tirith-guard.ts" = lib.mkIf config.agentsNix.core.enable {
      source = tirithPiGuard;
    };

    # pi-lens writes this file from its own menu. Seed advisory defaults once,
    # then leave the copy writable. Formatting and autofix stay off: the owner
    # decides when a file is rewritten.
    home.activation.seedPiLensPolicy = lib.hm.dag.entryAfter [ "writeBoundary" ] ''
      target="$HOME/.pi-lens/config.json"
      if [ ! -e "$target" ] && [ ! -L "$target" ]; then
        run mkdir -p "$HOME/.pi-lens"
        run install -m 0600 ${./config/pi/lens.json} "$target"
      fi
    '';

    # Agent types are read from the agent directory, not from a package
    # manifest, so link each reviewed role definition. Every file pins its own
    # model and tool allowlist; see docs/reference.md for the role table. A new
    # role needs one line here: home.file paths cannot be generated in the same
    # attribute set.
    home.file.".pi/agent/agents/reviewer.md".source = ./config/pi/agents/reviewer.md;
    home.file.".pi/agent/agents/scout.md".source = ./config/pi/agents/scout.md;
    home.file.".pi/agent/agents/implementer.md".source = ./config/pi/agents/implementer.md;

    home.file.".local/bin/pi" = lib.mkIf config.agentsNix.secretspec.enable {
      source = import ../lib/agent-wrapper.nix {
        inherit pkgs lib;
        manifest = "${config.xdg.configHome}/agents/secretspec.toml";
        inherit package;
        name = "pi";
        scope = "pi";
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
