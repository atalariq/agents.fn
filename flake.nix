{
  description = "Portable agent config, shared skills, and the core harness packages";

  nixConfig = {
    extra-substituters = [ "https://cache.nixos.org" ];
    extra-trusted-public-keys = [
      "cache.nixos.org-1:6NCHdD59X431o0gWypbMrAURkbJ16ZPMQFGspcDShjY="
    ];
  };

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs =
    { self, nixpkgs }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
        "aarch64-darwin"
        "x86_64-darwin"
      ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
      pkgsFor =
        system:
        import nixpkgs {
          inherit system;
          config.allowUnfree = true;
        };
      configTree = ./modules/config;
    in
    {
      # Harness packages come from nixpkgs. Only Aven needs a local recipe,
      # because it is not packaged there. There is no package-set flake input:
      # one nixpkgs pin is the whole dependency base.
      packages = forAllSystems (
        system:
        let
          pkgs = pkgsFor system;
        in
        {
          config = pkgs.runCommand "agents-config" { } ''
            mkdir -p "$out"
            cp -R ${configTree}/. "$out/"
          '';
          pi = pkgs.pi-coding-agent;
          opencode = pkgs.opencode;
          codex = pkgs.codex;
          claude = pkgs.claude-code;
          tirith = pkgs.tirith;
          aven = pkgs.callPackage ./packages/aven.nix { };
          agents-doctor = pkgs.writeShellScriptBin "agents-doctor" (
            builtins.readFile ./scripts/agents-doctor.sh
          );
          default = self.packages.${system}.pi;
        }
      );

      checks = forAllSystems (
        system:
        let
          pkgs = pkgsFor system;
        in
        {
          # The package is the tracked config tree; runtime state (auth,
          # sessions, plugin caches) is ignored by Git and must not appear.
          config = self.packages.${system}.config;
          link = pkgs.runCommand "link-tests" { nativeBuildInputs = [ pkgs.bash ]; } ''
            cd ${self}
            export HOME=$TMPDIR/home
            mkdir -p "$HOME"
            bash tests/test_link.sh
            touch $out
          '';
        }
      );

      formatter = forAllSystems (system: (pkgsFor system).nixfmt);

      devShells = forAllSystems (
        system:
        let
          pkgs = pkgsFor system;
        in
        {
          default = pkgs.mkShell {
            packages = with pkgs; [
              bash
              gitleaks
              git
              jq
              just
              nixfmt
              python3
            ];
          };
        }
      );
    };
}
