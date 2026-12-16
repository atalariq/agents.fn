{
  lib,
  stdenvNoCC,
  fetchFromGitHub,
}:
let
  version = "0.1.0";
  rev = "cfa25837e5aeaf50169b63b241cadac886e7de96";
  src = fetchFromGitHub {
    owner = "nozikov";
    repo = "herdr-usage-limits";
    inherit rev;
    hash = "sha256-PW31xq1Pyngv/z30R84JkzvEE49QEZKJ55YZTxBC2eE=";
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
