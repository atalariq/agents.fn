{
  lib,
  stdenvNoCC,
  fetchFromGitHub,
  fetchurl,
  nodejs,
}:
let
  # The only npm dependency, taken from upstream's package-lock.json. Unpacking
  # it here means the skill never runs `npm install` at runtime.
  marked = fetchurl {
    url = "https://registry.npmjs.org/marked/-/marked-18.0.11.tgz";
    hash = "sha512-HnslJfsZkRPBDJRHvVtAaWlZHEpSu7u8LgQuJCELjRKuWR+hpq4A7sLq3p8HaI9ypVoXDXxV34CsQJEe1+J5Aw==";
  };
in
stdenvNoCC.mkDerivation {
  pname = "explainer-skill";
  version = "0-unstable-2026-10-21";

  src = fetchFromGitHub {
    owner = "earendil-works";
    repo = "explainer";
    rev = "98935b002a16f64eccb6a060d726e16567913ff5";
    hash = "sha256-SM8AvpKHy0u+fRk4IHSBsrQYpZdaJnF1dlKe0h1oChI=";
  };

  dontConfigure = true;
  dontBuild = true;
  dontFixup = true;

  installPhase = ''
    runHook preInstall
    mkdir -p "$out/node_modules/marked"
    cp -R . "$out/"
    tar -xzf ${marked} --strip-components=1 -C "$out/node_modules/marked"
    runHook postInstall
  '';

  doInstallCheck = true;
  nativeInstallCheckInputs = [ nodejs ];
  installCheckPhase = ''
    runHook preInstallCheck
    node "$out/build.mjs" "$out/template.md" -o "$TMPDIR/book.html"
    grep -q "</html>" "$TMPDIR/book.html"
    runHook postInstallCheck
  '';

  meta = {
    description = "Skill that builds single-file HTML explainers from Markdown";
    homepage = "https://github.com/earendil-works/explainer";
    license = lib.licenses.mit;
  };
}
