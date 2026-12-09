# One harness per package. The binary comes from llm-agents; the wrapper only
# sets the directories the tool needs, then execs the real binary.
{
  pkgs,
  lib,
  name,
  binary,
  package,
  env ? { },
  seed ? null,
}:
let
  exports = lib.concatStringsSep "\n" (
    lib.mapAttrsToList (key: value: "export ${key}=${lib.escapeShellArg value}") env
  );
  seedBlock = lib.optionalString (seed != null) ''
    config_home="''${XDG_CONFIG_HOME:-$HOME/.config}"
    target="$config_home/${name}"
    if [ ! -e "$target/.seeded" ]; then
      mkdir -p "$target"
      cp -R ${seed}/* "$target"/
      touch "$target/.seeded"
    fi
    export XDG_CONFIG_HOME="$config_home"
  '';
in
pkgs.writeShellScriptBin name ''
  set -eu
  ${seedBlock}
  ${exports}
  exec ${package}/bin/${binary} "$@"
''
