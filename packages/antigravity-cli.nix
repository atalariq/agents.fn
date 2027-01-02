{
  lib,
  stdenv,
  stdenvNoCC,
  fetchurl,
  autoPatchelfHook,
}:
let
  version = "1.6.8";
  buildId = "6591656015822848";
  wholeVersion = "${version}-${buildId}";
  assets = {
    x86_64-linux = {
      url = "https://storage.googleapis.com/antigravity-public/antigravity-cli/${wholeVersion}/linux-x64/cli_linux_x64.tar.gz";
      hash = "sha512-sNRTTi3ZBGz5VGPdgyLyyeqlKsF+XK+imZwZDHIq08YX02n6xAJe6OliyEjqXJzwgdi+QeuFelnm54q+Y0E+Pw==";
    };
    aarch64-linux = {
      url = "https://storage.googleapis.com/antigravity-public/antigravity-cli/${wholeVersion}/linux-arm/cli_linux_arm64.tar.gz";
      hash = "sha512-0NUGPHh+2IXLzB3YajOm+YJOkyvMwNXwSPEwYZjnye++QvsVV/Yf4236OQBDb7CJ6TQ2kPQZESbrXEcgc76k7A==";
    };
  };
  asset =
    assets.${stdenv.hostPlatform.system}
      or (throw "Antigravity CLI has no official Linux binary for ${stdenv.hostPlatform.system}");
in
stdenvNoCC.mkDerivation {
  pname = "antigravity-cli";
  inherit version;

  src = fetchurl { inherit (asset) url hash; };

  sourceRoot = ".";

  nativeBuildInputs = [ autoPatchelfHook ];
  buildInputs = [ stdenv.cc.cc.lib ];

  dontConfigure = true;
  dontBuild = true;
  dontStrip = true;

  installPhase = ''
    runHook preInstall
    install -Dm755 antigravity "$out/bin/agy"
    runHook postInstall
  '';

  meta = {
    description = "Google's Antigravity TUI agent client from the official Linux release";
    homepage = "https://antigravity.google";
    changelog = "https://antigravity.google/changelog";
    license = lib.licenses.unfree;
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
    platforms = builtins.attrNames assets;
    mainProgram = "agy";
  };
}
