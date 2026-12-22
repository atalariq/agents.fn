{
  lib,
  stdenv,
  stdenvNoCC,
  fetchurl,
  autoPatchelfHook,
}:
let
  version = "8.5.19";
  assets = {
    x86_64-linux = {
      url = "https://github.com/SylphxAI/anymd/releases/download/v${version}/anymd-linux-x64-gnu.tar.gz";
      hash = "sha256-IjQNu0tiR7W84mhZ5JyT1E9AWb8m8qSFAOhZVvPEgU4=";
    };
    aarch64-linux = {
      url = "https://github.com/SylphxAI/anymd/releases/download/v${version}/anymd-linux-arm64-gnu.tar.gz";
      hash = "sha256-G8G/t1YZSMxlMDWBfnDNKq1FHuJsB9SdjItaHZtj0Xc=";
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
