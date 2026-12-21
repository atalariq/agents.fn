{
  lib,
  stdenvNoCC,
  fetchFromGitHub,
}:
let
  version = "0.1.0";
  rev = "9d71b43017e1e081a3d1f0c56cffdf78f71b1464";
  src = fetchFromGitHub {
    owner = "nozikov";
    repo = "herdr-usage-limits";
    inherit rev;
    hash = "sha256-SkkpiMKVm6lR56x5z1qO4ivyEMTKd77iVdsJezvSyts=";
  };
in
stdenvNoCC.mkDerivation {
  pname = "herdr-usage-limits";
  version = "${version}+${builtins.substring 0 7 rev}";

  inherit src;

  dontConfigure = true;
  dontBuild = true;

  installPhase = ''
    runHook preInstall
    mkdir -p "$out/share/herdr-app/mods" "$out/share/licenses/herdr-usage-limits"
    cp -R mods/usage-limits "$out/share/herdr-app/mods/usage-limits"
    install -Dm644 LICENSE "$out/share/licenses/herdr-usage-limits/LICENSE"
    runHook postInstall
  '';

  meta = {
    description = "Herdr status-bar mod for Claude, Codex, OpenCode and Pi usage";
    homepage = "https://github.com/nozikov/herdr-usage-limits";
    license = lib.licenses.mit;
    platforms = lib.platforms.linux;
  };
}
