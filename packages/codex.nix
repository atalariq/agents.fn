{
  lib,
  stdenv,
  stdenvNoCC,
  fetchurl,
  autoPatchelfHook,
}:
let
  version = "0.174.0";
  tag = "rust-v${version}";
  assets = {
    x86_64-linux = {
      file = "codex-x86_64-unknown-linux-musl";
      url = "https://github.com/openai/codex/releases/download/${tag}/codex-x86_64-unknown-linux-musl.tar.gz";
      hash = "sha256-9yRAMgTpxCzk1PfUo94Vsdeq2yZ80N2G4fjW5tpUrKE=";
    };
    aarch64-linux = {
      file = "codex-aarch64-unknown-linux-musl";
      url = "https://github.com/openai/codex/releases/download/${tag}/codex-aarch64-unknown-linux-musl.tar.gz";
      hash = "sha256-Dp0Wctq6vn/wrNt4Em1E+u+rp0gYBefxra1vluNxJ18=";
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
