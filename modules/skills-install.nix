# Install the shared skill library into the paths each harness reads.
#
# One canonical tree, one route per harness: Pi uses its package, OpenCode and
# Codex read ~/.agents/skills, Claude reads ~/.claude/skills, Antigravity reads
# ~/.gemini/config/skills. Manual-only skills are not installed for
# Antigravity, which has no invocation-hiding mechanism.
{
  config,
  lib,
  ...
}:
let
  cfg = config.agentsNix.skills;
  skills = builtins.readDir ./skills;
  names = builtins.filter (
    name: (skills.${name} == "directory") && (builtins.pathExists (./skills + "/${name}/SKILL.md"))
  ) (builtins.attrNames skills);
  manual = builtins.filter (
    name:
    lib.hasInfix "\ndisable-model-invocation: true\n" (
      builtins.readFile (./skills + "/${name}/SKILL.md")
    )
  ) names;
  install =
    base: prefix:
    (lib.listToAttrs (
      map (name: {
        name = "${base}/${prefix}${name}";
        value.source = ./skills + "/${name}";
      }) names
    ));
in
{
  options.agentsNix.skills.enable = lib.mkEnableOption "the shared skill library in the harness paths";

  config = lib.mkIf cfg.enable {
    home.file =
      install ".agents/skills" ""
      // lib.optionalAttrs config.agentsNix.claude.enable (install ".claude/skills" "")
      // lib.optionalAttrs config.agentsNix.antigravity.enable (
        builtins.removeAttrs (install ".gemini/config/skills" "") (
          map (name: ".gemini/config/skills/${name}") manual
        )
      );
  };
}
