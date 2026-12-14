{
  lib,
  runCommand,
  writeShellApplication,
  coreutils,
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
  defaults = "${configTree}/pi";
  standaloneSettings = runCommand "pi-standalone-settings.json" {
    nativeBuildInputs = [ jq ];
  } ''
    jq 'del(.subagents.agentOverrides)' ${defaults}/settings.json > "$out"
  '';
in
writeShellApplication {
  name = "pi";
  meta = {
    description = "Pi with a standalone profile seeded from the packaged defaults";
    mainProgram = "pi";
  };
  runtimeInputs = [ coreutils ];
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

    seed() {
      local source="$1" destination="$agent/$2"
      [[ ! -e "$destination" ]] || return 0
      mkdir -p "$(dirname "$destination")"
      cp -R --no-preserve=mode "$source" "$destination"
      chmod -R u+w "$destination"
    }

    seed ${standaloneSettings} settings.json
    seed ${defaults}/keybindings.json keybindings.json
    seed ${defaults}/mcp.json mcp.json
    seed ${defaults}/package.json package.json
    seed ${defaults}/pi-btw.json pi-btw.json
    seed ${defaults}/starline.json starline.json
    seed ${defaults}/web-search.json web-search.json
    seed ${defaults}/agents agents
    seed ${defaults}/prompts prompts
    seed ${defaults}/snippets snippets
    seed ${defaults}/themes themes
    seed ${defaults}/extensions extensions
    seed ${configTree}/agents/GLOBAL.md AGENTS.md
    seed ${skills} skills

    exec ${pi-runtime}/bin/pi --no-skills --skill "$agent/skills" "$@"
  '';
}
