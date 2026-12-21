{
  lib,
  stdenvNoCC,
  fetchurl,
}:
let
  version = "0.1.0";
  assets = {
    x86_64-linux = {
      target = "linux-x86_64";
      url = "https://github.com/ovestokke/herdr-app-ssh-links/releases/download/v${version}/herdr-app-ssh-links-linux-x86_64.tar.gz";
      hash = "sha256-24u2M0EUEhTWDAWiNLnf8cUrSqIzxjie4XZRjA0fGnw=";
    };
    aarch64-linux = {
      target = "linux-arm64";
      url = "https://github.com/ovestokke/herdr-app-ssh-links/releases/download/v${version}/herdr-app-ssh-links-linux-arm64.tar.gz";
      hash = "sha256-+bqnnf8UVhuBjaOWSqWcC9S4yfOFfP7F8OprXgNrJGE=";
    };
  };
  asset =
    assets.${stdenvNoCC.hostPlatform.system}
      or (throw "herdr-app-ssh-links has no official Linux release for ${stdenvNoCC.hostPlatform.system}");
in
stdenvNoCC.mkDerivation {
  pname = "herdr-app-ssh-links";
  inherit version;

  src = fetchurl { inherit (asset) url hash; };

  dontUnpack = true;
  dontConfigure = true;
  dontBuild = true;
  dontStrip = true;

  installPhase = ''
    runHook preInstall
    mkdir -p "$out/share/herdr-app"
    tar -xzf "$src" -C "$out/share"
    mv "$out/share/herdr-app-ssh-links-${asset.target}/mods" "$out/share/herdr-app/mods"
    runHook postInstall
  '';

  meta = {
    description = "SSH port-forwarding links mod for the Herdr desktop app";
    homepage = "https://github.com/ovestokke/herdr-app-ssh-links";
    license = lib.licenses.mit;
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
    platforms = builtins.attrNames assets;
  };
}
