{
  lib,
  stdenv,
  stdenvNoCC,
  fetchurl,
  autoPatchelfHook,
}:
let
  version = "1.6.5";
  buildId = "6498778992214016";
  wholeVersion = "${version}-${buildId}";
  assets = {
    x86_64-linux = {
      url = "https://storage.googleapis.com/antigravity-public/antigravity-cli/${wholeVersion}/linux-x64/cli_linux_x64.tar.gz";
      hash = "sha512-K5RWxG3SvnoYzy4rr4DWB3KgW2nT7WUwNRzGmBRxwCfcuT5vduqF2V6pDb9mMQFT9TDeEgeKKT8fiamh4e9AFQ==";
    };
    aarch64-linux = {
      url = "https://storage.googleapis.com/antigravity-public/antigravity-cli/${wholeVersion}/linux-arm/cli_linux_arm64.tar.gz";
      hash = "sha512-wjXFCoVvxQQ1CBBov+sks092u5U35GdWsPszzl0Qn+50SID0qIC2Pu7A9ICfRjWtHRc8PN3nCnWJW0Xr5rwbRg==";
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
