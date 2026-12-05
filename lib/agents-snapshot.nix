# The snapshot tool as activation sees it. Root, skills path and the local Pi
# package are baked here so the same script also runs from the Justfile with
# the repository paths.
{
  pkgs,
  lib,
  root,
  skillsPath,
  piPackage,
  script,
}:
let
  python = pkgs.python3.withPackages (ps: [ ps.tomlkit ]);
in
pkgs.writeShellScriptBin "agents-snapshot" ''
  exec ${python}/bin/python ${script} \
    --root ${lib.escapeShellArg root} \
    --skills-path ${lib.escapeShellArg skillsPath} \
    --pi-package ${lib.escapeShellArg piPackage} \
    "$@"
''
