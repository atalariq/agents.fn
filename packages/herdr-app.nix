{
  lib,
  stdenvNoCC,
  fetchurl,
  autoPatchelfHook,
  makeDesktopItem,
  copyDesktopItems,
  patchelf,
  stdenv,
  fontconfig,
  freetype,
  libGL,
  libxcb,
  libxkbcommon,
  vulkan-loader,
  wayland,
  zstd,
}:
let
  version = "0.1.21";
  assets = {
    x86_64-linux = {
      url = "https://releases.herdr.dev/app/${version}/herdr-app-linux-x86_64.tar.gz";
      hash = "sha256-vNUFWyMJJozdnn+ktt36Pjq8XG/7Ez3L5hzqRKSlHTU=";
    };
    aarch64-linux = {
      url = "https://releases.herdr.dev/app/${version}/herdr-app-linux-aarch64.tar.gz";
      hash = "sha256-z19gdynL0qZxQs7q37CAbO8HxzZ+TofcOADlPvuLv6I=";
    };
  };
  asset =
    assets.${stdenvNoCC.hostPlatform.system}
      or (throw "herdr-app has no official Linux release for ${stdenvNoCC.hostPlatform.system}");
  dlopenLibs = [
    libGL
    vulkan-loader
    wayland
  ];
in
stdenvNoCC.mkDerivation {
  pname = "herdr-desktop";
  inherit version;

  src = fetchurl { inherit (asset) url hash; };

  nativeBuildInputs = [
    autoPatchelfHook
    copyDesktopItems
    patchelf
  ];
  buildInputs = [
    stdenv.cc.cc.lib
    fontconfig
    freetype
    libGL
    libxcb
    libxkbcommon
    vulkan-loader
    wayland
    zstd
  ];

  dontUnpack = true;
  dontConfigure = true;
  dontBuild = true;
  dontStrip = true;

  desktopItems = [
    (makeDesktopItem {
      name = "herdr-app";
      desktopName = "Herdr";
      comment = "Terminals and coding agents that keep running";
      exec = "herdr-app";
      icon = "herdr-app";
      terminal = false;
      categories = [ "Development" ];
      startupWMClass = "herdr-app";
    })
  ];

  installPhase = ''
    runHook preInstall
    mkdir -p "$out/bin" "$out/share/licenses/herdr-desktop" "$out/share/icons/hicolor/scalable/apps" "$out/libexec-tmp"
    tar -xzf "$src" -C "$out/libexec-tmp"
    root="$out/libexec-tmp/herdr-app"
    install -Dm755 "$root/herdr-app" "$out/bin/herdr-app"
    install -Dm644 "$root/herdr-app.svg" "$out/share/icons/hicolor/scalable/apps/herdr-app.svg"
    install -Dm644 "$root/LICENSE" "$out/share/licenses/herdr-desktop/LICENSE"
    install -Dm644 "$root/THIRD-PARTY-NOTICES" "$out/share/licenses/herdr-desktop/THIRD-PARTY-NOTICES"
    rm -rf "$out/libexec-tmp"
    runHook postInstall
  '';

  postFixup = ''
    patchelf --add-rpath ${lib.makeLibraryPath dlopenLibs} $out/bin/herdr-app
  '';

  meta = {
    description = "Desktop app for persistent terminals and coding agents";
    homepage = "https://github.com/herdrdev/herdr-app";
    changelog = "https://github.com/herdrdev/herdr-app/blob/v${version}/CHANGELOG.md";
    license = with lib.licenses; [
      asl20
      ofl
      mit
    ];
    sourceProvenance = [ lib.sourceTypes.binaryNativeCode ];
    platforms = builtins.attrNames assets;
    mainProgram = "herdr-app";
  };
}
