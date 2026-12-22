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
      codeModeHostFile = "codex-code-mode-host-x86_64-unknown-linux-musl";
      codeModeHostUrl = "https://github.com/openai/codex/releases/download/${tag}/codex-code-mode-host-x86_64-unknown-linux-musl.tar.gz";
      codeModeHostHash = "sha256-ONbu0Km9fHqtnQOMmpw7rTbt9mm5UjrsRyOr7xGzdjo=";
    };
    aarch64-linux = {
      file = "codex-aarch64-unknown-linux-musl";
      url = "https://github.com/openai/codex/releases/download/${tag}/codex-aarch64-unknown-linux-musl.tar.gz";
      hash = "sha256-gi163cjBlsthpuNKb1+Vu9imCTLDSHhOcNZTVYIJegQ=";
      codeModeHostFile = "codex-code-mode-host-aarch64-unknown-linux-musl";
      codeModeHostUrl = "https://github.com/openai/codex/releases/download/${tag}/codex-code-mode-host-aarch64-unknown-linux-musl.tar.gz";
      codeModeHostHash = "sha256-fdZE+CSAoLRep+BZGypRU9MFLYST2VLvLb1NhWKyDTU=";
    };
  };
  asset =
    assets.${stdenv.hostPlatform.system}
      or (throw "Codex has no official Linux binary for ${stdenv.hostPlatform.system}");
  codeModeHostSrc = fetchurl {
    url = asset.codeModeHostUrl;
    hash = asset.codeModeHostHash;
  };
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
    tar -xzf "${codeModeHostSrc}" -C "$out/bin"
    mv "$out/bin/${asset.codeModeHostFile}" "$out/bin/codex-code-mode-host"
    chmod +x "$out/bin/codex-code-mode-host"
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
