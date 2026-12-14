{
  lib,
  stdenv,
  stdenvNoCC,
  fetchurl,
  autoPatchelfHook,
}:
let
  version = "1.3.0";
  assets = {
    x86_64-linux = {
      url = "https://github.com/rtk-ai/rtk/releases/download/v${version}/rtk-x86_64-unknown-linux-musl.tar.gz";
      hash = "sha256-ze+EExEVkmoanEKqTsJM2t+sQw11f5BCTTwHh2qoMWM=";
    };
    aarch64-linux = {
      url = "https://github.com/rtk-ai/rtk/releases/download/v${version}/rtk-aarch64-unknown-linux-gnu.tar.gz";
      hash = "sha256-hfQB6ZETaCekR/oOBEHPheadXvCyqZ2UqCWp+uOyGSs=";
    };
  };
  asset =
    assets.${stdenv.hostPlatform.system}
      or (throw "RTK has no official Linux binary for ${stdenv.hostPlatform.system}");
in
stdenvNoCC.mkDerivation {
  pname = "rtk";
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
    mkdir -p "$out/bin"
    tar -xzf "$src" -C "$out/bin" rtk
    chmod +x "$out/bin/rtk"
    runHook postInstall
  '';

  meta = {
    description = "RTK command output toolkit from the official Linux release";
    homepage = "https://github.com/rtk-ai/rtk";
    license = lib.licenses.mit;
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
    platforms = builtins.attrNames assets;
    mainProgram = "rtk";
  };
}
