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
  rtkPiHook = pkgs.runCommand "rtk-plan-aware.ts" { } ''
    hook=${agentPackages.rtk}/libexec/rtk/hooks/pi/rtk.ts
    anchor='      if (cmd.startsWith("rtk ")) return'
    if [ "$(grep -Fxc "$anchor" "$hook")" != 1 ]; then
      echo 'RTK Pi hook changed: review the Plan-aware rewrite guard' >&2
      exit 1
    fi
    printf '%s\n' 'import { planMode } from "${./config/pi/extensions/lib/plan-state.ts}";' > "$out"
    guarded=$(printf '%s\n%s' '      if (planMode(ctx.sessionManager?.getBranch()) !== "normal") return' "$anchor")
    substitute "$hook" guarded.ts --replace-fail "$anchor" "$guarded"
    cat guarded.ts >> "$out"
  '';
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
      cp -r ${./config/pi/package.json} "$out/package.json"
      cp -r ${./config/pi/extensions} "$out/extensions"
      cp -r ${./config/pi/themes} "$out/themes"
      ln -s ${../skills} "$out/skills"
    '';

    # Pi reads user instructions from the agent directory. Keep one source with
    # the other harnesses instead of a second copy.
    home.file.".pi/agent/AGENTS.md".text = builtins.readFile ./config/agents/GLOBAL.md;

    home.activation.seedPiPlanPolicy = lib.hm.dag.entryAfter [ "writeBoundary" ] ''
      target="$HOME/.pi/agent/pi-plan-mode.json"
      if [ ! -e "$target" ] && [ ! -L "$target" ]; then
        run mkdir -p "$HOME/.pi/agent"
        run install -m 0600 ${./config/pi/pi-plan-mode.json} "$target"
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
    # Core extensions are separate from the resource package: Pi auto-loads
    # files in this directory. RTK is rewrite-only; Tirith enforces blocks.
    home.file.".pi/agent/extensions/rtk.ts" = lib.mkIf config.agentsNix.core.enable {
      source = rtkPiHook;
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
