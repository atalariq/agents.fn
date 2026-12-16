{
  lib,
  stdenvNoCC,
  fetchurl,
  autoPatchelfHook,
  stdenv,
}:
let
  version = "0.7.0";
  assets = {
    x86_64-linux = {
      target = "x86_64-unknown-linux-gnu";
      url = "https://github.com/ChmaraX/herdr-gitview/releases/download/v${version}/herdr-gitview-app-x86_64-unknown-linux-gnu.tar.gz";
      hash = "sha256-xK7tZmZGpom/k3ayGrIwOFSLJdYO2qMcMQvapeRjIVo=";
    };
    aarch64-linux = {
      target = "aarch64-unknown-linux-gnu";
      url = "https://github.com/ChmaraX/herdr-gitview/releases/download/v${version}/herdr-gitview-app-aarch64-unknown-linux-gnu.tar.gz";
      hash = "sha256-NTW+a1x/yn84uWaihC4XhpnFn2rkx249uGG/UXsuZdk=";
    };
  };
  asset =
    assets.${stdenvNoCC.hostPlatform.system}
      or (throw "herdr-gitview has no official Linux release for ${stdenvNoCC.hostPlatform.system}");
in
stdenvNoCC.mkDerivation {
  pname = "herdr-gitview";
  inherit version;

  src = fetchurl { inherit (asset) url hash; };

  nativeBuildInputs = [ autoPatchelfHook ];
  buildInputs = [ stdenv.cc.cc.lib ];

  dontUnpack = true;
  dontConfigure = true;
  dontBuild = true;
  dontStrip = true;

  installPhase = ''
    runHook preInstall
    bundle="herdr-gitview-app-${asset.target}"
    mkdir -p "$out/bin" "$out/share/herdr-app"
    tar -xzf "$src" -C "$out/share"
    install -Dm755 "$out/share/$bundle/bin/herdr-gitview" "$out/bin/herdr-gitview"
    cp -R "$out/share/$bundle/herdr-app/mods" "$out/share/herdr-app/"
    cp "$out/share/$bundle/herdr-app/keys.json" "$out/share/herdr-app/keys.json"
    rm -rf "$out/share/$bundle"
    runHook postInstall
  '';

  meta = {
    description = "Git review panel for the Herdr desktop app";
    homepage = "https://github.com/ChmaraX/herdr-gitview";
    license = lib.licenses.mit;
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
    platforms = builtins.attrNames assets;
    mainProgram = "herdr-gitview";
  };
}
