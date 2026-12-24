{
  lib,
  stdenv,
  stdenvNoCC,
  fetchurl,
  autoPatchelfHook,
}:
let
  version = "2.1.358";
  assets = {
    x86_64-linux = {
      url = "https://github.com/anthropics/claude-code/releases/download/v${version}/claude-linux-x64.tar.gz";
      hash = "sha256-y/ADlCUFwk6ZdAEeWwboIo23/aeQ7EbQhTqd3d1ZpHY=";
    };
    aarch64-linux = {
      url = "https://github.com/anthropics/claude-code/releases/download/v${version}/claude-linux-arm64.tar.gz";
      hash = "sha256-jJ0ylCCtEOpQhtq+we3MqhgjPJ/cx2thxXXEmfzCP5c=";
    };
  };
  asset =
    assets.${stdenv.hostPlatform.system}
      or (throw "Claude Code has no official Linux binary for ${stdenv.hostPlatform.system}");
in
stdenvNoCC.mkDerivation {
  pname = "claude-code";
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
    tar -xzf "$src" -C "$out/bin"
    chmod +x "$out/bin/claude"
    runHook postInstall
  '';

  meta = {
    description = "Claude Code from the official Linux release";
    homepage = "https://github.com/anthropics/claude-code";
    license = lib.licenses.unfree;
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
    platforms = builtins.attrNames assets;
    mainProgram = "claude";
  };
}
