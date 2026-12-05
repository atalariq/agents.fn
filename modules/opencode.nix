{
  config,
  agentsNixInputs,
  pkgs,
  lib,
  ...
}:
let
  # Copy the composer defaults into the store instead of referencing the flake
  # source tree. The activation used to embed a flake-source path and failed
  # once that tree was collected.
  cliDefaults = pkgs.writeText "opencode-cli.json" (builtins.readFile ./config/opencode/cli.json);
  # llm-agents packages the v2 CLI as `opencode2`, but every recipe, hook and
  # skill in this repository calls `opencode`; expose exactly one name.
  package =
    let
      v2 = agentsNixInputs.llm-agents.packages.${pkgs.stdenv.hostPlatform.system}.opencode2;
    in
    pkgs.symlinkJoin {
      name = "opencode";
      paths = [ v2 ];
      postBuild = "mv $out/bin/opencode2 $out/bin/opencode";
    };
in
{

  options.agentsNix.opencode.enable = lib.mkEnableOption "opencode configuration";

  config = lib.mkIf config.agentsNix.opencode.enable {

    home.packages = [ package ];

    # Skills and AGENTS.md are authored in this repository. They stay
    # agent-read: no activation step, no generated content, so a direct link is
    # correct.
    xdg.configFile = {
      # Shared rules first, then the OpenCode-specific body. Both are rebuilt,
      # so the file is no longer live-edited; edit the two sources instead.
      "opencode/AGENTS.md".text =
        builtins.readFile ./config/agents/GLOBAL.md + "\n" + builtins.readFile ./config/opencode/AGENTS.md;
      # RTK ships a V2-compatible plugin that rewrites shell commands through
      # `rtk hook opencode`. Link the pinned package's copy instead of
      # snapshotting it, so the plugin and binary always match.
      "opencode/plugins/rtk.ts" = lib.mkIf config.agentsNix.core.enable {
        source = "${
          agentsNixInputs.llm-agents.packages.${pkgs.stdenv.hostPlatform.system}.rtk
        }/libexec/rtk/hooks/opencode/rtk.ts";
      };
      # Tirith's upstream setup is MCP-only; this plugin enforces a check on
      # native shell calls.
      "opencode/plugins/tirith" = lib.mkIf config.agentsNix.core.enable {
        source = ./config/opencode/plugins/tirith;
      };
    };

    # Native CLI/MCP commands rewrite this file, so keep the working profile
    # writable and seed a minimal default (direct DeepSeek + opt-out of sharing).
    xdg.configFile."dotfiles/templates/opencode-cli.json".source = cliDefaults;

    # Back up and migrate only shared composer keys; unrelated CLI settings survive.
    home.activation.mergeOpencodeCli = lib.hm.dag.entryAfter [ "seedAgentProfiles" ] ''
      target=${lib.escapeShellArg "${config.xdg.configHome}/opencode/cli.json"}
      defaults=${lib.escapeShellArg "${cliDefaults}"}
      if [[ -f "$target" ]]; then
        # jq keeps the last duplicate key; refuse before any backup or write.
        run ${pkgs.python3}/bin/python ${../../../../scripts/agents/json-profile-check.py} --opencode "$target" || {
          printf 'opencode profile migration refused: invalid JSON in %s\n' "$target" >&2
          exit 1
        }
        backup="$target.dotfiles-keybinds-backup"
        if [[ ! -e "$backup" ]]; then
          tmp_backup=$(run ${pkgs.coreutils}/bin/mktemp "$target.backup.XXXXXX")
          trap 'run ${pkgs.coreutils}/bin/rm -f -- "$tmp_backup"' EXIT
          run ${pkgs.jq}/bin/jq --slurpfile d "$defaults" '
            ($d[0].keybinds | keys) as $keys
            | {keybinds: ((.keybinds // {}) | with_entries(select(.key as $key | $keys | index($key))))}
          ' "$target" > "$tmp_backup"
          run ${pkgs.coreutils}/bin/chmod 600 "$tmp_backup"
          run ${pkgs.coreutils}/bin/ln -T -- "$tmp_backup" "$backup"
          run ${pkgs.coreutils}/bin/rm -f -- "$tmp_backup"
        fi
        tmp=$(run ${pkgs.coreutils}/bin/mktemp "$target.XXXXXX")
        run ${pkgs.jq}/bin/jq --slurpfile d "$defaults" '
          .keybinds = ((.keybinds // {}) * $d[0].keybinds)
          | .plugins = ((.plugins // [])
              | map(select((.package // "") | startswith("@leohenon/opencode-vim-plugin") | not)))
        ' "$target" > "$tmp"
        run ${pkgs.coreutils}/bin/chmod 600 "$tmp"
        run ${pkgs.coreutils}/bin/mv -- "$tmp" "$target"
      fi
    '';

    home.file.".local/bin/opencode" = lib.mkIf config.agentsNix.secretspec.enable {
      source = import ../lib/agent-wrapper.nix {
        inherit pkgs lib;
        manifest = "${config.xdg.configHome}/agents/secretspec.toml";
        inherit package;
        name = "opencode";
      };
    };
  };
}
