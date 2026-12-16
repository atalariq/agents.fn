{
  lib,
  stdenvNoCC,
  fetchurl,
}:
let
  version = "0.1.23";
  assets = {
    x86_64-linux = {
      url = "https://releases.herdr.dev/core/${version}/herdr-core-linux-x86_64.tar.gz";
      hash = "sha256-wneaGD2NrlGD4Io0krf8sk6V1domOGQoNlqISpwCBm0=";
    };
    aarch64-linux = {
      url = "https://releases.herdr.dev/core/${version}/herdr-core-linux-aarch64.tar.gz";
      hash = "sha256-fqLUo+0dW4uTMx9yZmqr9uIZ3HPBeRqEq0/0pu+TSD0=";
    };
  };
  asset =
    assets.${stdenvNoCC.hostPlatform.system}
      or (throw "herdr-core has no official Linux release for ${stdenvNoCC.hostPlatform.system}");
in
stdenvNoCC.mkDerivation {
  pname = "herdr-core";
  inherit version;

  src = fetchurl { inherit (asset) url hash; };

  dontUnpack = true;
  dontConfigure = true;
  dontBuild = true;
  dontStrip = true;

  installPhase = ''
    runHook preInstall
    mkdir -p "$out/bin" "$out/share/licenses/herdr-core" "$out/libexec-tmp"
    tar -xzf "$src" -C "$out/libexec-tmp"
    install -Dm755 "$out/libexec-tmp/herdr-core" "$out/bin/herdr-core"
    ln -s herdr-core "$out/bin/hc"
    install -Dm644 "$out/libexec-tmp/LICENSE" "$out/share/licenses/herdr-core/LICENSE"
    install -Dm644 "$out/libexec-tmp/THIRD-PARTY-NOTICES" "$out/share/licenses/herdr-core/THIRD-PARTY-NOTICES"
    rm -rf "$out/libexec-tmp"
    runHook postInstall
  '';

  meta = {
    description = "Persistent terminal and coding agent backend for Herdr";
    homepage = "https://github.com/herdrdev/herdr-core";
    license = with lib.licenses; [
      asl20
      mit
    ];
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
    platforms = builtins.attrNames assets;
    mainProgram = "hc";
  };
}
