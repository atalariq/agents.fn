# Pairing and launch helper for `xmsg serve` over Tailscale. The Tailscale CLI
# comes from the host: it must match the running daemon.
{
  lib,
  stdenv,
  writeShellApplication,
  python3,
  openssl,
  iproute2,
  systemd,
  xmsg,
}:

writeShellApplication {
  name = "xmsg-federation";
  runtimeInputs = [
    openssl
    xmsg
  ]
  ++ lib.optionals stdenv.hostPlatform.isLinux [
    iproute2
    systemd
  ];
  text = ''exec ${python3}/bin/python3 -I ${../scripts/xmsg-federation.py} "$@"'';
}
