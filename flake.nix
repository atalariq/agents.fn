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
      ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
      pkgsFor =
        system:
        import nixpkgs {
          inherit system;
          config.allowUnfree = true;
        };
      configTree = ./config;
    in
    {
      # Use the pinned nixpkgs for CLI tools where available.
      packages = forAllSystems (
        system:
        let
          pkgs = pkgsFor system;
          anymd = pkgs.callPackage ./packages/anymd.nix { };
          pi-runtime = pkgs.callPackage ./packages/pi-runtime.nix {
            inherit anymd;
            tesseract = pkgs.tesseract.override {
              enableLanguages = [
                "eng"
                "ind"
              ];
            };
          };
        in
        {
          config = pkgs.runCommand "agents-config" { } ''
            mkdir -p "$out"
            cp -R ${configTree}/. "$out/"
          '';
          inherit pi-runtime anymd;
          pi = pkgs.callPackage ./packages/pi.nix {
            inherit pi-runtime;
            configTree = ./config;
            skillsTree = ./skills;
          };
          opencode = pkgs.callPackage ./packages/opencode.nix { };
          codex = pkgs.callPackage ./packages/codex.nix { };
          claude = pkgs.callPackage ./packages/claude.nix { };
          antigravity-cli = pkgs.callPackage ./packages/antigravity-cli.nix { };
          agent-browser = pkgs.callPackage ./packages/agent-browser.nix { };
          codegraph = pkgs.callPackage ./packages/codegraph.nix { };
          rtk = pkgs.callPackage ./packages/rtk.nix { };
          aven = pkgs.callPackage ./packages/aven.nix { };
          herdr-core = pkgs.callPackage ./packages/herdr-core.nix { };
          herdr-app = pkgs.callPackage ./packages/herdr-app.nix { };
          herdr-nvim = pkgs.callPackage ./packages/herdr-nvim.nix { };
          herdr-gitview = pkgs.callPackage ./packages/herdr-gitview.nix { };
          herdr-app-ssh-links = pkgs.callPackage ./packages/herdr-app-ssh-links.nix { };
          herdr-usage-limits = pkgs.callPackage ./packages/herdr-usage-limits.nix { };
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
          pi-profiles =
            pkgs.runCommand "pi-profile-tests"
              {
                nativeBuildInputs = [
                  pkgs.bash
                  pkgs.coreutils
                  pkgs.python3
                ];
              }
              ''
                bash ${self}/tests/test_pi_profiles.sh \
                  ${self.packages.${system}.pi}/bin/pi \
                  ${self.packages.${system}.pi-runtime}/bin/pi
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

          bench = pkgs.mkShell {
            name = "model-bench";
            packages = [ pkgs.python3 ];
          };
        }
      );
    };
}
