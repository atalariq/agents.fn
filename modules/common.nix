# Shared option schema and file/package builder for agents.fn modules.
# Platform modules (hjem, nixos, darwin) stay thin wrappers around this helper.
{
  self,
  xmsg,
}:
{
  mkOptions =
    {
      lib,
      pkgs,
      cfg,
    }:
    let
      isDarwin = pkgs.stdenv.hostPlatform.isDarwin;
      mkDefaultEnable =
        description:
        lib.mkOption {
          type = lib.types.bool;
          default = true;
          inherit description;
        };
    in
    {
      enable = lib.mkEnableOption "the agents.fn harnesses, config, skills, and tools";
      user = lib.mkOption {
        type = lib.types.str;
        default = "";
        description = "Account that owns the linked files, packages, and user services.";
      };
      homeDirectory = lib.mkOption {
        type = lib.types.str;
        default = if isDarwin then "/Users/${cfg.user}" else "/home/${cfg.user}";
        defaultText = lib.literalExpression ''"/home/<user>" or "/Users/<user>"'';
        description = "Home directory of the managed user.";
      };
      live = lib.mkOption {
        type = lib.types.nullOr lib.types.str;
        default = null;
        description = "Local checkout of agents.fn to symlink configs and skills against for zero-rebuild edits.";
      };
      skills.enable = mkDefaultEnable "shared flattened skills from agents.fn";
      syncMutableConfigs.enable = lib.mkEnableOption "syncing managed MCP, hook, and permission entries into mutable Claude and Codex configs on activation";
      harnesses = {
        pi.enable = mkDefaultEnable "Pi runtime and profile files";
        opencode.enable = mkDefaultEnable "OpenCode CLI and config";
        codex.enable = mkDefaultEnable "Codex CLI and config";
        claude.enable = mkDefaultEnable "Claude Code CLI and config";
        agy.enable = mkDefaultEnable "Antigravity CLI (agy) and config";
      };
      tools = {
        aven.enable = mkDefaultEnable "Aven task manager";
        rtk.enable = mkDefaultEnable "rtk output optimizer";
        codegraph.enable = mkDefaultEnable "CodeGraph MCP server and CLI";
        agentBrowser.enable = mkDefaultEnable "agent-browser CLI and MCP server";
        anymd.enable = mkDefaultEnable "anymd PDF/document converter";
        doctor.enable = mkDefaultEnable "agents-doctor diagnostic script";
        agentRetry = {
          enable = lib.mkEnableOption "agent-retry daemon and CLI for resuming quota-stopped sessions";
          service.enable = mkDefaultEnable "background user service for agent-retry serve";
          linkPluginDirectory = lib.mkEnableOption "linking the entire OpenCode plugins directory for homes already symlinked to a live checkout";
        };
        xmsg = {
          enable = mkDefaultEnable "xmsg cross-harness messaging bus and overlays";
          service.enable = mkDefaultEnable "user service for local xmsg serve";
          federation = {
            enable = lib.mkEnableOption "xmsg mTLS federation listener and peers configuration";
            listen = lib.mkOption {
              type = lib.types.nullOr lib.types.str;
              default = null;
              example = "100.64.0.10:7788";
              description = "Explicit federation listen address (IP:PORT). Leave null when tailscale.enable is true.";
            };
            tailscale = {
              enable = lib.mkEnableOption "dynamic Tailscale CGNAT (100.64.0.0/10) address discovery with local-only fallback when offline or unprovisioned";
              port = lib.mkOption {
                type = lib.types.port;
                default = 7788;
                description = "TCP port bound on the host's Tailscale IPv4 address for mTLS federation.";
              };
            };
            certFile = lib.mkOption {
              type = lib.types.nullOr lib.types.str;
              default = "${cfg.homeDirectory}/.config/xmsg/fed.crt";
              defaultText = lib.literalExpression ''"${cfg.homeDirectory}/.config/xmsg/fed.crt"'';
              description = "Path to the federation TLS certificate (PEM).";
            };
            keyFile = lib.mkOption {
              type = lib.types.nullOr lib.types.str;
              default = "${cfg.homeDirectory}/.config/xmsg/fed.key";
              defaultText = lib.literalExpression ''"${cfg.homeDirectory}/.config/xmsg/fed.key"'';
              description = "Path to the federation TLS private key (PEM).";
            };
            peersFile = lib.mkOption {
              type = lib.types.nullOr lib.types.str;
              default = "${cfg.homeDirectory}/.config/xmsg/peers.json";
              defaultText = lib.literalExpression ''"${cfg.homeDirectory}/.config/xmsg/peers.json"'';
              description = "Path to the federation peers configuration file (JSON).";
            };
          };
        };
      };
    };

  mkSpec =
    {
      lib,
      pkgs,
      cfg,
    }:
    let
      system = pkgs.stdenv.hostPlatform.system;
      packages = self.packages.${system} or { };
      xmsgPkg = packages.xmsg or (xmsg.packages.${system}.default or null);
      agentRetryPkg = packages.agent-retry or null;
      codexPkg = packages.codex or null;
      agyPkg = packages.antigravity-cli or null;
      explainerPkg = packages.explainer or null;
      selfStore = "${../.}";
      base = if cfg.live != null then cfg.live else selfStore;
      sourceFor = relative: "${base}/${relative}";
      xmsgEnabled = cfg.tools.xmsg.enable;

      mergeHooksJq = ''
        .[0] as $base | .[1] as $ov |
        ($base * $ov)
        | .hooks = (
            ((($base.hooks // {}) | keys) + (($ov.hooks // {}) | keys) | unique)
            | map({ key: ., value: (($base.hooks[.] // []) + ($ov.hooks[.] // [])) })
            | from_entries
          )
      '';

      claudeMcpWithXmsg =
        pkgs.runCommand "claude-mcp-with-xmsg.json"
          {
            nativeBuildInputs = [ pkgs.jq ];
          }
          ''
            jq -s '.[0] * .[1]' \
              ${../config/claude/mcp.json} \
              ${../config/claude/mcp-xmsg.json} > "$out"
          '';

      claudeSettingsWithXmsg =
        pkgs.runCommand "claude-settings-with-xmsg.json"
          {
            nativeBuildInputs = [ pkgs.jq ];
          }
          ''
            jq -s '${mergeHooksJq}
              | .permissions = (
                  (($base.permissions // {}) * ($ov.permissions // {}))
                  | .allow = ((($base.permissions.allow // []) + ($ov.permissions.allow // [])) | unique)
                )' \
              ${../config/claude/settings.json} \
              ${../config/claude/settings-xmsg.json} > "$out"
          '';

      opencodeConfigWithXmsg =
        pkgs.runCommand "opencode-config-with-xmsg.jsonc"
          {
            nativeBuildInputs = [
              pkgs.python3
              pkgs.jq
            ];
          }
          ''
            python3 - ${../config/opencode/opencode.jsonc} > base.json <<'PY'
            import json, re, sys
            from pathlib import Path

            raw = Path(sys.argv[1]).read_text(encoding="utf-8")
            # Strip // and /* */ comments outside JSON string literals, plus trailing commas.
            token_re = re.compile(r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/')
            cleaned = token_re.sub(lambda m: m.group(0) if m.group(0).startswith('"') else "", raw)
            cleaned = re.sub(r",(\s*[}\]])", r"\1", cleaned)
            json.loads(cleaned)
            sys.stdout.write(cleaned)
            PY
            jq -s '.[0] * .[1]' \
              base.json \
              ${../config/opencode/mcp-xmsg.json} > "$out"
          '';

      codexHooksWithXmsg =
        pkgs.runCommand "codex-hooks-with-xmsg.json"
          {
            nativeBuildInputs = [ pkgs.jq ];
          }
          ''
            # Only these two xmsg events can emit the misleading resume notice.
            # Rewrite the overlay before merging so the Rex hook stays untouched.
            jq -s --arg adapter "${pkgs.python3}/bin/python3 -I ${../scripts/codex-xmsg-hook.py} ${xmsgPkg}/bin/xmsg" '
              .[1].hooks.SessionStart[0].hooks[0].command = ($adapter + " SessionStart")
              | .[1].hooks.UserPromptSubmit[0].hooks[0].command = ($adapter + " UserPromptSubmit")
              | ${mergeHooksJq}' \
              ${../config/codex/hooks.json} \
              ${../config/codex/hooks-xmsg.json} > "$out"
          '';

      codexSettingsWithXmsg = pkgs.runCommand "codex-settings-with-xmsg.toml" { } ''
        cat ${../config/codex/settings.toml} > "$out"
        printf '\n' >> "$out"
        cat ${../config/codex/xmsg.toml} >> "$out"
      '';

      claudeMcpStore = if xmsgEnabled then claudeMcpWithXmsg else "${../config/claude/mcp.json}";
      claudeSettingsStore =
        if xmsgEnabled then claudeSettingsWithXmsg else "${../config/claude/settings.json}";
      codexSettingsStore =
        if xmsgEnabled then codexSettingsWithXmsg else "${../config/codex/settings.toml}";
      codexHooksStore = if xmsgEnabled then codexHooksWithXmsg else "${../config/codex/hooks.json}";

      piFiles = lib.optionalAttrs cfg.harnesses.pi.enable {
        ".pi/agent/AGENTS.md".source = sourceFor "config/agents/GLOBAL.md";
        ".pi/agent/settings.json".source = sourceFor "config/pi/settings.json";
        ".pi/agent/pi-fff.json".source = sourceFor "config/pi/pi-fff.json";
        ".pi/agent/keybindings.json".source = sourceFor "config/pi/keybindings.json";
        ".pi/agent/mcp-adapter.json".source = sourceFor "config/pi/mcp-adapter.json";
        ".pi/agent/package.json".source = sourceFor "config/pi/package.json";
        ".pi/agent/web-search.json".source = sourceFor "config/pi/web-search.json";
        ".config/pi/web-search.json".source = sourceFor "config/pi/web-search.json";
        ".pi/agent/pi-blackhole/pi-blackhole-config.json".source =
          sourceFor "config/pi/pi-blackhole/pi-blackhole-config.json";
        ".pi/agent/agents".source = sourceFor "config/pi/agents";
        ".pi/agent/extensions".source = sourceFor "config/pi/extensions";
        ".pi/agent/prompts".source = sourceFor "config/pi/prompts";
        ".pi/agent/themes/wana.json".source = sourceFor "config/pi/themes/wana.json";
        ".pi-lens/config.json".source = sourceFor "config/pi-lens/config.json";
      };

      # Use the packaged Claude Code, not the SDK's bundled copy, which is another
      # version and needs nix-ld on NixOS. Its hooks and plugins stay out of
      # bridge turns because Pi already has its own.
      piClaudeBridge =
        lib.optionalAttrs (cfg.harnesses.pi.enable && cfg.harnesses.claude.enable && packages ? claude)
          {
            ".pi/agent/claude-bridge.json".source = pkgs.writeText "claude-bridge.json" (
              builtins.toJSON {
                provider = {
                  pathToClaudeCodeExecutable = "${packages.claude}/bin/claude";
                  userSettings = false;
                };
              }
            );
          };

      opencodeFiles = lib.optionalAttrs cfg.harnesses.opencode.enable {
        ".config/opencode/AGENTS.md".source = sourceFor "config/opencode/AGENTS.md";
        ".config/opencode/cli.json".source = sourceFor "config/opencode/cli.json";
        ".config/opencode/opencode.jsonc".source =
          if xmsgEnabled then opencodeConfigWithXmsg else sourceFor "config/opencode/opencode.jsonc";
        ".config/opencode/providers.json".source = sourceFor "config/opencode/providers.json";
      };

      # A link below a live plugins symlink would overwrite the checkout itself.
      retryPlugin =
        lib.optionalAttrs
          (cfg.harnesses.opencode.enable && cfg.tools.agentRetry.enable && agentRetryPkg != null)
          (
            if cfg.tools.agentRetry.linkPluginDirectory then
              { ".config/opencode/plugins".source = sourceFor "config/opencode/plugins"; }
            else
              {
                ".config/opencode/plugins/agent-retry.ts".source =
                  sourceFor "config/opencode/plugins/agent-retry.ts";
              }
          );

      claudeFiles = lib.optionalAttrs cfg.harnesses.claude.enable (
        {
          ".claude/CLAUDE.md".source = sourceFor "config/claude/CLAUDE.md";
          ".claude/themes/wana.json".source = sourceFor "config/claude/themes/wana.json";
          ".claude/statusline.sh".source = sourceFor "config/claude/statusline.sh";
          ".claude/mcp.json".source =
            if xmsgEnabled then claudeMcpWithXmsg else sourceFor "config/claude/mcp.json";
        }
        // lib.optionalAttrs (!cfg.syncMutableConfigs.enable) {
          ".claude/settings.json".source =
            if xmsgEnabled then claudeSettingsWithXmsg else sourceFor "config/claude/settings.json";
        }
        // lib.optionalAttrs xmsgEnabled {
          ".claude/skills/xmsg" = {
            source = "${xmsg}/assets/claude/xmsg";
            clobber = false;
          };
        }
      );

      codexFiles = lib.optionalAttrs cfg.harnesses.codex.enable {
        ".codex/AGENTS.md".source = sourceFor "config/codex/AGENTS.md";
        ".codex/hooks.json".source =
          if xmsgEnabled then codexHooksWithXmsg else sourceFor "config/codex/hooks.json";
        ".codex/settings.toml".source =
          if xmsgEnabled then codexSettingsWithXmsg else sourceFor "config/codex/settings.toml";
      };

      agyFiles = lib.optionalAttrs cfg.harnesses.agy.enable (
        {
          ".gemini/config/AGENTS.md".source = sourceFor "config/agy/AGENTS.md";
          ".gemini/config/mcp_config.json".source = sourceFor "config/agy/mcp_config.json";
        }
        // lib.optionalAttrs xmsgEnabled {
          ".gemini/config/plugins/xmsg".source = sourceFor "config/agy/plugins/xmsg";
        }
      );

      # Skill slugs are discovered purely from the flake tree, while their
      # symlinks follow `base` so edits to existing SKILL.md files apply live.
      skillTree = ../skills;
      skills = lib.optionalAttrs cfg.skills.enable (
        lib.listToAttrs (
          lib.concatMap
            (
              category:
              let
                categoryPath = "${skillTree}/${category}";
              in
              map
                (name: {
                  name = ".agents/skills/${name}";
                  value = {
                    source = sourceFor "skills/${category}/${name}";
                    clobber = false;
                  };
                })
                (
                  lib.filter (name: builtins.pathExists "${categoryPath}/${name}/SKILL.md") (
                    builtins.attrNames (builtins.readDir categoryPath)
                  )
                )
            )
            (
              lib.filter (name: (builtins.readDir skillTree).${name} == "directory") (
                builtins.attrNames (builtins.readDir skillTree)
              )
            )
        )
        // lib.optionalAttrs (explainerPkg != null) {
          ".agents/skills/explainer" = {
            source = "${explainerPkg}";
            clobber = false;
          };
        }
        // lib.optionalAttrs xmsgEnabled {
          ".agents/skills/xmsg" = {
            source = "${xmsg}/assets/claude/xmsg";
            clobber = false;
          };
        }
      );

      maybePkg = enabled: pkg: lib.optional (enabled && pkg != null) pkg;

      selectedPackages =
        maybePkg cfg.harnesses.pi.enable (packages.pi-runtime or null)
        ++ maybePkg cfg.harnesses.opencode.enable (packages.opencode or null)
        ++ maybePkg cfg.harnesses.codex.enable codexPkg
        ++ maybePkg cfg.harnesses.claude.enable (packages.claude or null)
        ++ maybePkg cfg.harnesses.agy.enable agyPkg
        ++ maybePkg cfg.tools.rtk.enable (packages.rtk or null)
        ++ maybePkg cfg.tools.codegraph.enable (packages.codegraph or null)
        ++ maybePkg cfg.tools.agentBrowser.enable (packages.agent-browser or null)
        ++ maybePkg cfg.tools.aven.enable (packages.aven or null)
        ++ maybePkg cfg.tools.anymd.enable (packages.anymd or null)
        ++ maybePkg cfg.tools.doctor.enable (packages.agents-doctor or null)
        ++ maybePkg cfg.tools.agentRetry.enable agentRetryPkg
        ++ maybePkg xmsgEnabled xmsgPkg
        ++ maybePkg fedEnabled xmsgFederationPkg;

      fed = cfg.tools.xmsg.federation;
      fedEnabled = xmsgEnabled && fed.enable;

      xmsgBaseServeArgs = [
        "serve"
      ]
      ++ lib.optionals (cfg.harnesses.agy.enable && agyPkg != null) [
        "--agy-exe"
        "${agyPkg}/bin/agy"
      ]
      ++ lib.optionals (cfg.harnesses.codex.enable && codexPkg != null) [
        "--codex-exe"
        "${codexPkg}/bin/codex"
        "--codex-home"
        "${cfg.homeDirectory}/.codex"
      ];

      # Built from the host's nixpkgs so it shares the host's Python.
      xmsgFederationPkg = pkgs.callPackage ../packages/xmsg-federation.nix { xmsg = xmsgPkg; };
      fedDynamic = fedEnabled && fed.tailscale.enable && fed.listen == null;
      fedFileArgs = [
        "--port"
        (toString fed.tailscale.port)
        "--cert-file"
        fed.certFile
        "--key-file"
        fed.keyFile
        "--peers-file"
        fed.peersFile
      ];

      xmsgServeArgs =
        lib.optionals fedDynamic (
          [
            "${xmsgFederationPkg}/bin/xmsg-federation"
            "launch"
          ]
          ++ fedFileArgs
          ++ [ "--" ]
        )
        ++ [ "${xmsgPkg}/bin/xmsg" ]
        ++ xmsgBaseServeArgs
        ++ lib.optionals (fedEnabled && fed.listen != null) [
          "--fed-listen"
          fed.listen
          "--fed-cert"
          fed.certFile
          "--fed-key"
          fed.keyFile
          "--peers-file"
          fed.peersFile
        ];

      xmsgPromoteArgs = [
        "${xmsgFederationPkg}/bin/xmsg-federation"
        "promote"
      ]
      ++ fedFileArgs;

      syncArgs = [
        "${pkgs.python3}/bin/python3"
        "${../scripts/sync-agent-harnesses.py}"
        "--home"
        cfg.homeDirectory
        "--xmsg-enabled"
        (lib.boolToString xmsgEnabled)
      ]
      ++ lib.optionals cfg.harnesses.claude.enable [
        "--claude-mcp"
        "${claudeMcpStore}"
        "--claude-settings"
        "${claudeSettingsStore}"
      ]
      ++ lib.optionals cfg.harnesses.codex.enable [
        "--codex-settings"
        "${codexSettingsStore}"
        "--codex-hooks"
        "${codexHooksStore}"
      ];
    in
    {
      inherit
        xmsgEnabled
        fedEnabled
        fedDynamic
        xmsgPkg
        agentRetryPkg
        codexPkg
        agyPkg
        xmsgServeArgs
        xmsgPromoteArgs
        syncArgs
        ;
      files =
        piFiles
        // piClaudeBridge
        // opencodeFiles
        // retryPlugin
        // claudeFiles
        // codexFiles
        // agyFiles
        // skills;
      packages = selectedPackages;
    };
}
