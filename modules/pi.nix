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

    # A live host links the checkout as the whole agent directory: one entry,
    # so config edits apply without a rebuild and no per-file declaration can
    # overlap it. Runtime state (sessions, npm, auth.json) lands in the same
    # tree and modules/config/pi/.gitignore keeps it out of Git.
    home.file.".pi/agent" = lib.mkIf (piLive != null) {
      source = mkLive "modules/config/pi";
    };

    # Without a checkout the runtime copy is authoritative, so each file comes
    # from the store.
    home.file.".pi/agent/AGENTS.md" = lib.mkIf (piLive == null) {
      text = builtins.readFile ./config/agents/GLOBAL.md;
    };
    home.file.".pi/agent/snippets" = lib.mkIf (piLive == null) {
      source = ./config/pi/snippets;
    };

    # Tirith enforces blocks; pi-rtk-optimizer owns output compaction, so no
    # separate RTK hook is installed. The guard resolves `tirith` from PATH.
    home.file.".pi/agent/extensions/tirith-guard.ts" =
      lib.mkIf (config.agentsNix.core.enable && piLive == null)
        {
          source = ./config/pi/extensions/tirith-guard.ts;
        };

    # pi-lens writes its config from its own menu. Without a checkout, seed
    # advisory defaults once and leave the copy writable. Formatting and
    # autofix stay off: the owner decides when a file is rewritten.
    home.activation.seedPiLensPolicy = lib.mkIf (piLive == null) (
      lib.hm.dag.entryAfter [ "writeBoundary" ] ''
        target="$HOME/.pi-lens/config.json"
        if [ ! -e "$target" ] && [ ! -L "$target" ]; then
          run mkdir -p "$HOME/.pi-lens"
          run install -m 0600 ${./config/pi-lens/config.json} "$target"
        fi
      ''
    );

    # Older generations wrote these directories one file at a time. Convert
    # them before the link step, or Home Manager writes store links through the
    # directory symlink into the checkout. Runtime state is moved back inside
    # the linked directory, where the .gitignore files keep it untracked.
    home.activation.linkAgentDirs = lib.mkIf (piLive != null) (
      lib.hm.dag.entryBefore [ "writeBoundary" ] ''
        adopt_directory() {
          target="$1"
          checkout="$2"
          runtime="$3"
          if [ -L "$target" ] || [ ! -d "$target" ]; then
            return 0
          fi
          run mv "$target" "$target.pre-link"
          run ln -s "$checkout" "$target"
          for name in $runtime; do
            if [ -e "$target.pre-link/$name" ]; then
              run mv "$target.pre-link/$name" "$target/$name"
            fi
          done
          echo "adopt_directory: $target now links to $checkout; leftover backup at $target.pre-link"
        }
        adopt_directory "$HOME/.pi/agent" "${piLive}/modules/config/pi" \
          "auth.json crashes.json models-store.json mcp-auth.json trust.json pi-tool.json sessions npm missions pi-subagents pi-web-access"
        adopt_directory "$HOME/.pi-lens" "${piLive}/modules/config/pi-lens" \
          "bin logs pip-tools projects rules tools instances.json orphan-backstop.json probe-cache.json bus-events.log cascade.log extension.log latency.log read-guard.log review-graph.log sessionstart.log tree-sitter.log word-index.log"
      ''
    );

    # On a live host the checkout is the whole directory, so caches and logs
    # sit beside the config and stay untracked by config/pi-lens/.gitignore.
    home.file.".pi-lens" = lib.mkIf (piLive != null) {
      source = mkLive "modules/config/pi-lens";
    };

    # A live host reads themes, prompts and extensions from the linked
    # directory above, so there is nothing left to declare per file.

    # Agent types are read from the agent directory, not from a package
    # manifest, so link each reviewed role definition. Every file pins its own
    # model and tool allowlist; see docs/reference.md for the role table. A new
    # role needs one line here: home.file paths cannot be generated in the same
    # attribute set.
    home.file.".pi/agent/agents/reviewer.md" = lib.mkIf (piLive == null) {
      source = ./config/pi/agents/reviewer.md;
    };
    home.file.".pi/agent/agents/scout.md" = lib.mkIf (piLive == null) {
      source = ./config/pi/agents/scout.md;
    };
    home.file.".pi/agent/agents/implementer.md" = lib.mkIf (piLive == null) {
      source = ./config/pi/agents/implementer.md;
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
