{
  lib,
  stdenvNoCC,
  fetchurl,
  autoPatchelfHook,
  stdenv,
  zlib,
}:
let
  version = "1.4.0";
  assets = {
    x86_64-linux = {
      target = "x86_64-unknown-linux-gnu";
      url = "https://github.com/ChmaraX/herdr-nvim/releases/download/v${version}/herdr-nvim-app-x86_64-unknown-linux-gnu.tar.gz";
      hash = "sha256-1igSW3L4MRSFukFlcG305ATzEZMZsJFj1IigkKnIuDk=";
    };
    aarch64-linux = {
      target = "aarch64-unknown-linux-gnu";
      url = "https://github.com/ChmaraX/herdr-nvim/releases/download/v${version}/herdr-nvim-app-aarch64-unknown-linux-gnu.tar.gz";
      hash = "sha256-uXi/p2CVwXAU5cSoDPALTuO0ug9wTKXJ0lOU2qaz4x8=";
    };
  };
  asset =
    assets.${stdenvNoCC.hostPlatform.system}
      or (throw "herdr-nvim has no official Linux release for ${stdenvNoCC.hostPlatform.system}");
in
stdenvNoCC.mkDerivation {
  pname = "herdr-nvim";
  inherit version;

  src = fetchurl { inherit (asset) url hash; };

  nativeBuildInputs = [ autoPatchelfHook ];
  buildInputs = [
    stdenv.cc.cc.lib
    zlib
  ];

  dontUnpack = true;
  dontConfigure = true;
  dontBuild = true;
  dontStrip = true;

  installPhase = ''
    runHook preInstall
    bundle="herdr-nvim-app-${asset.target}"
    mkdir -p "$out/share/herdr-app/mods" "$out/share/herdr-nvim/runtime/bin" "$out/bin"
    tar -xzf "$src" -C "$out/share"
    mv "$out/share/$bundle/bin/herdr-nvim" "$out/share/herdr-nvim/runtime/bin/herdr-nvim"
    mv "$out/share/$bundle/bin/herdr-nvim-launch" "$out/bin/herdr-nvim-launch"
    cp -R "$out/share/$bundle/lua" "$out/share/$bundle/plugin" "$out/share/herdr-nvim/runtime/"
    cp -R "$out/share/$bundle/herdr-app/mods" "$out/share/herdr-app/"
    cp "$out/share/$bundle/herdr-app/keys.json" "$out/share/herdr-app/keys.json"
    rm -rf "$out/share/$bundle"
    runHook postInstall
  '';

  meta = {
    description = "Neovim integrated into the Herdr desktop workspace";
    homepage = "https://github.com/ChmaraX/herdr-nvim";
    license = lib.licenses.mit;
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
    platforms = builtins.attrNames assets;
  };
}
