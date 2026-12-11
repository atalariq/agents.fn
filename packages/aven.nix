# Aven, built from its canonical upstream release.
#
# `aven` is not in nixpkgs. This recipe pins the release and builds only the CLI
# crate; the mobile bindings in the same repository are not needed here. Tests
# are skipped: the upstream suite compiles a 130k-line crate in release mode and
# needs system binaries the sandbox lacks, while `versionCheckHook` still proves
# the binary starts.
{
  lib,
  stdenv,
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

rustPlatform.buildRustPackage (finalAttrs: {
  pname = "aven";
  version = "0.1.56";

  src = fetchFromGitHub {
    owner = "raine";
    repo = "aven";
    tag = "v${finalAttrs.version}";
    hash = "sha256-1If2URNOXgKxyisXqGLxCmeBF7n5BY7MOh35eLc6dz8=";
  };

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

  meta = {
    description = "Local-first task manager for power users and agents";
    homepage = "https://github.com/raine/aven";
    changelog = "https://github.com/raine/aven/blob/v${finalAttrs.version}/CHANGELOG.md";
    license = lib.licenses.mit;
    mainProgram = "aven";
    platforms = lib.platforms.unix;
  };
})
