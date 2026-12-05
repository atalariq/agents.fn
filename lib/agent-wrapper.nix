# One wrapper per harness: load the agent secret scope, then exec the real
# binary. The manifest is passed explicitly so it is never discovered by
# walking up from a project directory.
{
  pkgs,
  lib,
  manifest,
  package,
  name,
  # Which SecretSpec scope this harness needs. Keep it smallest that works.
  scope ? "agents",
  extraArgs ? [ ],
  extraEnv ? { },
}:
pkgs.writeShellScript "agent-${name}" ''
  set -eu
  ${lib.concatLines (
    lib.mapAttrsToList (key: value: "export ${key}=${lib.escapeShellArg value}") extraEnv
  )}
  export PATH=${
    lib.makeBinPath [
      pkgs.secretspec
      pkgs.bitwarden-cli
    ]
  }:$PATH
  exec ${pkgs.secretspec}/bin/secretspec --file ${lib.escapeShellArg manifest} --reason "agent launch" run --scope ${scope} -- \
    ${package}/bin/${name} ${lib.escapeShellArgs extraArgs} "$@"
''
