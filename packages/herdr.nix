{ herdr, writeShellApplication }:
writeShellApplication {
  name = "herdr";
  meta.description = "Herdr terminal multiplexer with a portable default config";
  text = ''
    config="''${XDG_CONFIG_HOME:-$HOME/.config}/herdr/config.toml"
    if [[ -z "''${HERDR_CONFIG_PATH:-}" ]]; then
      if [[ -f "$config" ]]; then
        export HERDR_CONFIG_PATH="$config"
      else
        export HERDR_CONFIG_PATH=${../config/herdr/config.toml}
      fi
    fi
    exec ${herdr}/bin/herdr "$@"
  '';
}
