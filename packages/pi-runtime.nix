{
  lib,
  stdenv,
  stdenvNoCC,
  fetchurl,
  autoPatchelfHook,
  makeWrapper,
  anymd,
  fd,
  libxcb,
  poppler-utils,
  ripgrep,
  tesseract,
}:
let
  version = "1.10.0";
  assets = {
    x86_64-linux = {
      url = "https://github.com/earendil-works/pi/releases/download/v${version}/pi-linux-x64.tar.gz";
      hash = "sha256-nTq2PIj5l0t0UmsgZZL1Cy725YWKUBbRdKAjSyimvYI=";
    };
    aarch64-linux = {
      url = "https://github.com/earendil-works/pi/releases/download/v${version}/pi-linux-arm64.tar.gz";
      hash = "sha256-ikgbOhZ/hEKBPiJjsfYCWplICsObHQL4QbRieosqqro=";
    };
  };
  asset =
    assets.${stdenv.hostPlatform.system}
      or (throw "Pi has no official Linux binary for ${stdenv.hostPlatform.system}");
in
stdenvNoCC.mkDerivation {
  pname = "pi-runtime";
  inherit version;

  src = fetchurl { inherit (asset) url hash; };

  nativeBuildInputs = [
    autoPatchelfHook
    makeWrapper
  ];
  buildInputs = [
    stdenv.cc.cc.lib
    libxcb
  ];

  dontUnpack = true;
  dontConfigure = true;
  dontBuild = true;
  dontStrip = true;

  installPhase = ''
    runHook preInstall
    mkdir -p "$out/libexec/pi" "$out/bin"
    tar -xzf "$src" -C "$out/libexec"
    chmod +x "$out/libexec/pi/pi"

    makeWrapper "$out/libexec/pi/pi" "$out/bin/pi" \
      --prefix PATH : ${
        lib.makeBinPath [
          anymd
          fd
          poppler-utils
          ripgrep
          tesseract
        ]
      } \
      --set-default PI_SKIP_VERSION_CHECK 1 \
      --set-default PI_PACKAGE_DIR "$out/libexec/pi"
    runHook postInstall
  '';

  meta = {
    description = "Pi coding agent runtime from the official Linux release";
    homepage = "https://github.com/earendil-works/pi";
    changelog = "https://github.com/earendil-works/pi/releases/tag/v${version}";
    license = lib.licenses.mit;
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
    platforms = builtins.attrNames assets;
    mainProgram = "pi";
  };
}
