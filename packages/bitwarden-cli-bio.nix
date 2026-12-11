# The npm package ships the compiled dist/ only, so there is nothing to build.
# This wrapper exists because the official CLI still gates desktop biometric
# unlock behind the server-side `biometrics-sdk-ipc` flag.
{
  lib,
  stdenvNoCC,
  fetchurl,
  makeWrapper,
  nodejs,
  bitwarden-cli,
}:
stdenvNoCC.mkDerivation (finalAttrs: {
  pname = "bitwarden-cli-bio";
  version = "1.4.4";

  src = fetchurl {
    url = "https://registry.npmjs.org/bitwarden-cli-bio/-/${finalAttrs.pname}-${finalAttrs.version}.tgz";
    hash = "sha256-KaanJ8CJ8mWh4hRSpwjs57h4EjkhdDXRHTPfnsjjSM0=";
  };

  nativeBuildInputs = [ makeWrapper ];

  dontBuild = true;

  installPhase = ''
    runHook preInstall
    mkdir -p $out/lib/bitwarden-cli-bio $out/bin
    cp -r dist package.json $out/lib/bitwarden-cli-bio/
    makeWrapper ${nodejs}/bin/node $out/bin/bwbio \
      --add-flags $out/lib/bitwarden-cli-bio/dist/index.js \
      --prefix PATH : ${lib.makeBinPath [ bitwarden-cli ]}
    runHook postInstall
  '';

  meta = {
    description = "Bitwarden CLI wrapper that unlocks through Bitwarden Desktop biometrics";
    homepage = "https://github.com/jeanregisser/bitwarden-cli-bio";
    license = lib.licenses.mit;
    mainProgram = "bwbio";
    platforms = lib.platforms.linux ++ lib.platforms.darwin;
  };
})
