{
  lib,
  stdenv,
  stdenvNoCC,
  fetchurl,
  autoPatchelfHook,
}:
let
  version = "1.6.7";
  assets = {
    x86_64-linux = {
      dir = "codegraph-linux-x64";
      url = "https://github.com/colbymchenry/codegraph/releases/download/v${version}/codegraph-linux-x64.tar.gz";
      hash = "sha256-VZEL74BTmXxf/QIk6H1lQ6SY8K16wyBFj7M99mIhehY=";
    };
    aarch64-linux = {
      dir = "codegraph-linux-arm64";
      url = "https://github.com/colbymchenry/codegraph/releases/download/v${version}/codegraph-linux-arm64.tar.gz";
      hash = "sha256-vBYoocGu1Y2wiXb8v38pfJoWa2oRLAnKCMWIVJxOTew=";
    };
  };
  asset =
    assets.${stdenv.hostPlatform.system}
      or (throw "CodeGraph has no official Linux binary for ${stdenv.hostPlatform.system}");
in
stdenvNoCC.mkDerivation {
  pname = "codegraph";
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
    mkdir -p "$out/libexec" "$out/bin"
    tar -xzf "$src" -C "$out/libexec"
    mv "$out/libexec/${asset.dir}" "$out/libexec/codegraph"
    ln -s "$out/libexec/codegraph/bin/codegraph" "$out/bin/codegraph"
    runHook postInstall
  '';

  meta = {
    description = "CodeGraph local code intelligence CLI from the official Linux release";
    homepage = "https://github.com/colbymchenry/codegraph";
    license = lib.licenses.mit;
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
    platforms = builtins.attrNames assets;
    mainProgram = "codegraph";
  };
}
