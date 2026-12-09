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
  piLive = config.agentsNix.pi.live;
  mkLive = rel: config.lib.file.mkOutOfStoreSymlink "${piLive}/${rel}";
  # A live host loads the repository's extensions, themes, and prompts from the
  # checkout, so the package must not register the store copies as well.
  dropKeys = lib.concatStringsSep " | " (
    lib.optional skillsShared "del(.pi.skills)"
    ++ lib.optionals (piLive != null) [
      "del(.pi.extensions)"
      "del(.pi.themes)"
      "del(.pi.prompts)"
    ]
  );
  packageManifest =
    if dropKeys == "" then
      ./config/pi/package.json
    else
      pkgs.runCommand "agents-pi-package.json" { nativeBuildInputs = [ pkgs.jq ]; } ''
        jq '${dropKeys}' ${./config/pi/package.json} > $out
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
    live = lib.mkOption {
      type = lib.types.nullOr lib.types.str;
      default = null;
      description = "Checkout path whose Pi config files are linked directly, so edits apply without a rebuild.";
    };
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
    home.file.".pi/agent/AGENTS.md" =
      if config.agentsNix.pi.live == null then
        { text = builtins.readFile ./config/agents/GLOBAL.md; }
      else
        {
          source = config.lib.file.mkOutOfStoreSymlink "${config.agentsNix.pi.live}/modules/config/agents/GLOBAL.md";
        };

    # Snippets are plain files the /snippet command lists at call time.
    home.file.".pi/agent/snippets" =
      if config.agentsNix.pi.live == null then
        { source = ./config/pi/snippets; }
      else
        {
          source = config.lib.file.mkOutOfStoreSymlink "${config.agentsNix.pi.live}/modules/config/pi/snippets";
        };

    # Live hosts edit these files in the checkout; other hosts keep the
    # snapshot workflow, where the runtime copy is authoritative.
    home.file.".pi/agent/settings.json" = lib.mkIf (config.agentsNix.pi.live != null) {
      source = config.lib.file.mkOutOfStoreSymlink "${config.agentsNix.pi.live}/modules/config/pi/settings.json";
    };
    home.file.".pi/agent/model-router.json" = lib.mkIf (config.agentsNix.pi.live != null) {
      source = config.lib.file.mkOutOfStoreSymlink "${config.agentsNix.pi.live}/modules/config/pi/model-router.json";
    };
    home.file.".pi/agent/open-tui.json" = lib.mkIf (config.agentsNix.pi.live != null) {
      source = config.lib.file.mkOutOfStoreSymlink "${config.agentsNix.pi.live}/modules/config/pi/open-tui.json";
    };
    home.file.".pi/agent/web-search.json" = lib.mkIf (config.agentsNix.pi.live != null) {
      source = config.lib.file.mkOutOfStoreSymlink "${config.agentsNix.pi.live}/modules/config/pi/web-search.json";
    };
    home.file.".pi/agent/keybindings.json" = lib.mkIf (config.agentsNix.pi.live != null) {
      source = config.lib.file.mkOutOfStoreSymlink "${config.agentsNix.pi.live}/modules/config/pi/keybindings.json";
    };
    home.file.".pi/agent/pi-btw.json" = lib.mkIf (config.agentsNix.pi.live != null) {
      source = config.lib.file.mkOutOfStoreSymlink "${config.agentsNix.pi.live}/modules/config/pi/pi-btw.json";
    };
    home.file.".pi/agent/slye.json" = lib.mkIf (config.agentsNix.pi.live != null) {
      source = config.lib.file.mkOutOfStoreSymlink "${config.agentsNix.pi.live}/modules/config/pi/slye.json";
    };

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
    home.activation.seedPiLensPolicy = lib.mkIf (piLive == null) (
      lib.hm.dag.entryAfter [ "writeBoundary" ] ''
        target="$HOME/.pi-lens/config.json"
        if [ ! -e "$target" ] && [ ! -L "$target" ]; then
          run mkdir -p "$HOME/.pi-lens"
          run install -m 0600 ${./config/pi/lens.json} "$target"
        fi
      ''
    );

    home.file.".pi-lens/config.json" = lib.mkIf (piLive != null) {
      source = mkLive "modules/config/pi/lens.json";
    };

    home.file.".pi/agent/themes" = lib.mkIf (piLive != null) {
      source = mkLive "modules/config/pi/themes";
    };
    home.file.".pi/agent/prompts" = lib.mkIf (piLive != null) {
      source = mkLive "modules/config/pi/prompts";
    };
    home.file.".pi/agent/extensions/lib" = lib.mkIf (piLive != null) {
      source = mkLive "modules/config/pi/extensions/lib";
    };
    home.file.".pi/agent/extensions/home-path.ts" = lib.mkIf (piLive != null) {
      source = mkLive "modules/config/pi/extensions/home-path.ts";
    };
    home.file.".pi/agent/extensions/notify.ts" = lib.mkIf (piLive != null) {
      source = mkLive "modules/config/pi/extensions/notify.ts";
    };
    home.file.".pi/agent/extensions/ssh-host.ts" = lib.mkIf (piLive != null) {
      source = mkLive "modules/config/pi/extensions/ssh-host.ts";
    };
    home.file.".pi/agent/extensions/snippets.ts" = lib.mkIf (piLive != null) {
      source = mkLive "modules/config/pi/extensions/snippets.ts";
    };
    home.file.".pi/agent/extensions/title.ts" = lib.mkIf (piLive != null) {
      source = mkLive "modules/config/pi/extensions/title.ts";
    };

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
