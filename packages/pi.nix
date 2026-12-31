{
  lib,
  runCommand,
  writeShellApplication,
  coreutils,
  nodejs,
  jq,
  pi-runtime,
  configTree,
  skillsTree,
}:
let
  skills = runCommand "pi-skills" { } ''
    mkdir -p "$out"
    for dir in ${skillsTree}/*/*/; do
      [ -f "$dir/SKILL.md" ] || continue
      cp -R "$dir" "$out/$(basename "$dir")"
    done
  '';
  standaloneSettings =
    runCommand "pi-standalone-settings.json"
      {
        nativeBuildInputs = [ jq ];
      }
      ''
        # The Claude bridge needs a subscription login and a host-specific
        # path, so the seeded profile leaves it out.
        jq 'del(.subagents.agentOverrides, .deviceId)
          | .packages |= map(select(startswith("npm:pi-claude-bridge@") | not))' ${configTree}/pi/settings.json > "$out"
      '';
  defaults = runCommand "pi-defaults" { } ''
    mkdir -p "$out"
    cp -R ${configTree}/pi/. "$out/"
    rm -f "$out/.gitignore" "$out/settings.json"
    cp ${standaloneSettings} "$out/settings.json"
    cp ${configTree}/agents/GLOBAL.md "$out/AGENTS.md"
    cp -R ${skills} "$out/skills"
    chmod -R u+w "$out"
  '';
in
writeShellApplication {
  name = "pi";
  meta = {
    description = "Pi with a standalone profile seeded from the packaged defaults";
    mainProgram = "pi";
  };
  runtimeInputs = [
    coreutils
    nodejs
  ];
  text = ''
    profile="''${XDG_STATE_HOME:-$HOME/.local/state}/pi/standalone"
    agent="$profile/agent"
    explicit=0

    if [[ -n "''${PI_CODING_AGENT_DIR:-}" ]]; then
      explicit=1
    fi
    for arg in "$@"; do
      case "$arg" in
        --agent-dir|--agent-dir=*) explicit=1 ;;
      esac
    done
    if (( explicit )); then
      exec ${pi-runtime}/bin/pi "$@"
    fi

    export PI_CODING_AGENT_DIR="$agent"
    mkdir -p "$agent"
    if [ -f "$agent/settings.json" ]; then
      node ${../scripts/migrate-standalone-settings.mjs} "$agent/settings.json" ${defaults}/settings.json || true
    fi
    cp -R --no-preserve=mode --update=none ${defaults}/. "$agent"/

    exec ${pi-runtime}/bin/pi --no-skills --skill "$agent/skills" "$@"
  '';
}
