{
  lib,
  stdenv,
  stdenvNoCC,
  fetchurl,
  autoPatchelfHook,
}:
let
  version = "0.179.0";
  tag = "rust-v${version}";
  assets = {
    x86_64-linux = {
      file = "codex-x86_64-unknown-linux-musl";
      url = "https://github.com/openai/codex/releases/download/${tag}/codex-x86_64-unknown-linux-musl.tar.gz";
      hash = "sha256-i0ZdIchVR5g+K0x4n1wFB1t0b8/3zWdFW2VIHHjJPnQ=";
    };
    aarch64-linux = {
      file = "codex-aarch64-unknown-linux-musl";
      url = "https://github.com/openai/codex/releases/download/${tag}/codex-aarch64-unknown-linux-musl.tar.gz";
      hash = "sha256-gi163cjBlsthpuNKb1+Vu9imCTLDSHhOcNZTVYIJegQ=";
    };
  };
  asset =
    assets.${stdenv.hostPlatform.system}
      or (throw "Codex has no official Linux binary for ${stdenv.hostPlatform.system}");
in
stdenvNoCC.mkDerivation {
  pname = "codex";
  inherit version;

  src = fetchurl { inherit (asset) url hash; };

  nativeBuildInputs = [ autoPatchelfHook ];

  dontUnpack = true;
  dontConfigure = true;
  dontBuild = true;
  dontStrip = true;

  installPhase = ''
    runHook preInstall
    mkdir -p "$out/bin"
    tar -xzf "$src" -C "$out/bin"
    mv "$out/bin/${asset.file}" "$out/bin/codex"
    chmod +x "$out/bin/codex"
    runHook postInstall
  '';

  meta = {
    description = "Codex terminal coding agent from the official Linux release";
    homepage = "https://github.com/openai/codex";
    license = lib.licenses.asl20;
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
    platforms = builtins.attrNames assets;
    mainProgram = "codex";
  };
}
