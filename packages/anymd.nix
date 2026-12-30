{
  lib,
  stdenv,
  stdenvNoCC,
  fetchurl,
  autoPatchelfHook,
}:
let
  version = "8.6.0";
  assets = {
    x86_64-linux = {
      url = "https://github.com/SylphxAI/anymd/releases/download/v${version}/anymd-linux-x64-gnu.tar.gz";
      hash = "sha256-gibaU6nyOZcIPlq7dSznpHxXsJCZ8GftQuFicDMlCvY=";
    };
    aarch64-linux = {
      url = "https://github.com/SylphxAI/anymd/releases/download/v${version}/anymd-linux-arm64-gnu.tar.gz";
      hash = "sha256-Nsz1T4jiMQc7NlsZaDCSNoiXpMD40HWSpIP7FRXKWdI=";
    };
  };
  asset =
    assets.${stdenv.hostPlatform.system}
      or (throw "anymd has no official Linux binary for ${stdenv.hostPlatform.system}");
in
stdenvNoCC.mkDerivation {
  pname = "anymd";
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
    tar -xzf "$src" -C "$out/bin" anymd
    chmod +x "$out/bin/anymd"
    runHook postInstall
  '';

  meta = {
    description = "Local document-to-Markdown CLI and MCP server from the official Linux release";
    homepage = "https://github.com/SylphxAI/anymd";
    changelog = "https://github.com/SylphxAI/anymd/releases/tag/v${version}";
    license = lib.licenses.mit;
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
    platforms = builtins.attrNames assets;
    mainProgram = "anymd";
  };
}
