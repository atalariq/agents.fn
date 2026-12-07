# Install the shared skill library into the paths each harness reads.
#
# Skills live one level down, grouped by use case: `skills/<category>/<slug>/`.
# The group is for navigation only; every harness still sees the flat slug.
{
  config,
  lib,
  ...
}:
let
  cfg = config.agentsNix.skills;
  categories = lib.filterAttrs (_: type: type == "directory") (builtins.readDir ../skills);
  entries = lib.concatLists (
    lib.mapAttrsToList (
      category: _:
      let
        group = ../skills + "/${category}";
        children = lib.filterAttrs (_: type: type == "directory") (builtins.readDir group);
      in
      lib.mapAttrsToList (slug: _: {
        inherit slug;
        path = group + "/${slug}";
      }) (lib.filterAttrs (slug: _: builtins.pathExists (group + "/${slug}/SKILL.md")) children)
    ) categories
  );
  manual = builtins.filter (
    entry:
    lib.hasInfix "\ndisable-model-invocation: true\n" (builtins.readFile (entry.path + "/SKILL.md"))
  ) entries;
  install =
    base: prefix:
    lib.listToAttrs (
      map (entry: {
        name = "${base}/${prefix}${entry.slug}";
        value.source = entry.path;
      }) entries
    );
in
{
  options.agentsNix.skills.enable = lib.mkEnableOption "the shared skill library in the harness paths";

  config = lib.mkIf cfg.enable {
    home.file =
      install ".agents/skills" ""
      // lib.optionalAttrs config.agentsNix.claude.enable (install ".claude/skills" "")
      // lib.optionalAttrs config.agentsNix.antigravity.enable (
        builtins.removeAttrs (install ".gemini/config/skills" "") (
          map (entry: ".gemini/config/skills/${entry.slug}") manual
        )
      );
  };
}
