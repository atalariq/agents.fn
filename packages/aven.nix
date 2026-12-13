# Aven, from its canonical upstream release.
#
# `aven` is not in nixpkgs. On Linux the published release is a single
# statically linked binary, so compiling a 130k-line Rust crate for it buys
# nothing; only `skills/`, which the tarball leaves out, is taken from the source
# checkout. On Darwin the release ships an `.app` bundle rather than a bare CLI,
# so that branch keeps building from source.
#
# Tests are skipped on both branches: the upstream suite needs system binaries
# the sandbox lacks, while `versionCheckHook` still proves the binary starts.
{
  lib,
  stdenv,
  stdenvNoCC,
  fetchurl,
  fetchFromGitHub,
  rustPlatform,
  cacert,
  git,
  pkg-config,
  aws-lc,
  sqlite,
  zstd,
  versionCheckHook,
}:

let
  pname = "aven";
  version = "0.1.56";

  arch = if stdenv.hostPlatform.isAarch64 then "arm64" else "amd64";

  # The checkout supplies skills/ on Linux and is the build input on Darwin.
  upstream = fetchFromGitHub {
    owner = "raine";
    repo = "aven";
    tag = "v${version}";
    hash = "sha256-1If2URNOXgKxyisXqGLxCmeBF7n5BY7MOh35eLc6dz8=";
  };

  meta = {
    description = "Local-first task manager for power users and agents";
    homepage = "https://github.com/raine/aven";
    changelog = "https://github.com/raine/aven/blob/v${version}/CHANGELOG.md";
    license = lib.licenses.mit;
    mainProgram = "aven";
    platforms = lib.platforms.unix;
  };
in
if stdenv.hostPlatform.isLinux then
  stdenvNoCC.mkDerivation {
    inherit pname version meta;

    src = fetchurl {
      url = "https://github.com/raine/aven/releases/download/v${version}/${pname}-linux-${arch}.tar.gz";
      hash =
        if arch == "arm64" then
          "sha256-+ONunvYmQvpi9aGZmsr81LsVoRaGmV8j6itRihf0BX8="
        else
          "sha256-7DqAZqqi4BS8QL0wlzufeoYDsmLvozaQ9Afe0AI4y7E=";
    };

    # The tarball holds `aven` at its root, with no directory to call a source
    # root.
    sourceRoot = ".";

    dontBuild = true;
    dontStrip = true;

    installPhase = ''
      install -Dm755 aven $out/bin/aven
      install -d $out/share/aven
      cp -r ${upstream}/skills $out/share/aven/skills
    '';

    doInstallCheck = true;
    nativeInstallCheckInputs = [ versionCheckHook ];
  }
else
  rustPlatform.buildRustPackage {
    inherit pname version meta;

    src = upstream;

    cargoHash = "sha256-pyOxHreqeO4fDI7pL6UjctOZhLayYQuCDpKIV5H4ILo=";

    nativeBuildInputs = [ pkg-config ];
    buildInputs = [
      aws-lc
      sqlite
      zstd
    ];

    # Nix unpacks into "source"; the crate infers its project name from the
    # checkout directory.
    postUnpack = ''
      mv source aven
      export sourceRoot=aven
    '';

    cargoBuildFlags = [
      "--package"
      "aven"
    ];

    env = {
      RUST_MIN_STACK = "4194304";
      AWS_LC_SYS_USE_SYSTEM = "1";
      LIBSQLITE3_SYS_USE_PKG_CONFIG = "1";
      ZSTD_SYS_USE_PKG_CONFIG = "1";
    };

    doCheck = false;

    postInstall = ''
      install -d $out/share/aven
      cp -r skills $out/share/aven/skills
    '';

    doInstallCheck = true;
    nativeInstallCheckInputs = [ versionCheckHook ];

    nativeCheckInputs = [
      cacert
      git
      sqlite
    ];
  }
