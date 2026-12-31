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
    xmsg = {
      url = "github:sini/xmsg/5bcb9d8999156dcf924850a1c1411185f116245c";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };

  outputs =
    {
      self,
      nixpkgs,
      xmsg,
    }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
        "aarch64-darwin"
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
          isLinux = pkgs.stdenv.hostPlatform.isLinux;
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
          linuxPackages = pkgs.lib.optionalAttrs isLinux {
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
          };
          commonPackages = {
            config = pkgs.runCommand "agents-config" { } ''
              mkdir -p "$out"
              cp -R ${configTree}/. "$out/"
            '';
            aven = pkgs.callPackage ./packages/aven.nix { };
            explainer = pkgs.callPackage ./packages/explainer.nix { };
            xmsg = xmsg.packages.${system}.default;
            xmsg-federation = pkgs.callPackage ./packages/xmsg-federation.nix {
              xmsg = xmsg.packages.${system}.default;
            };
            agents-doctor = pkgs.writeShellScriptBin "agents-doctor" (
              builtins.readFile ./scripts/agents-doctor.sh
            );
            agent-retry = pkgs.writeShellApplication {
              name = "agent-retry";
              runtimeInputs = [
                pkgs.python3
                xmsg.packages.${system}.default
              ];
              text = ''exec ${pkgs.python3}/bin/python3 ${./scripts/agent-retry.py} "$@"'';
            };
          };
          suitePaths = [
            commonPackages.aven
            commonPackages.xmsg
            commonPackages.agents-doctor
            commonPackages.agent-retry
          ]
          ++ pkgs.lib.optionals isLinux [
            linuxPackages.pi-runtime
            linuxPackages.opencode
            linuxPackages.codex
            linuxPackages.claude
            linuxPackages.antigravity-cli
            linuxPackages.agent-browser
            linuxPackages.codegraph
            linuxPackages.rtk
            linuxPackages.anymd
          ];
          suite = pkgs.buildEnv {
            name = "agents-fn-suite";
            paths = suitePaths;
          };
        in
        commonPackages
        // linuxPackages
        // {
          inherit suite;
          default = if isLinux then linuxPackages.pi else suite;
        }
      );

      hjemModules = {
        default = import ./modules/hjem.nix { inherit self xmsg; };
        agents-fn = self.hjemModules.default;
      };

      nixosModules = {
        default = import ./modules/nixos.nix { inherit self xmsg; };
        agents-fn = self.nixosModules.default;
      };

      darwinModules = {
        default = import ./modules/darwin.nix { inherit self xmsg; };
        agents-fn = self.darwinModules.default;
      };

      checks = forAllSystems (
        system:
        let
          pkgs = pkgsFor system;
        in
        {
          # The package is the tracked config tree; runtime state (auth,
          # sessions, plugin caches) is ignored by Git and must not appear.
          config = self.packages.${system}.config;
          suite = self.packages.${system}.suite;
        }
        // pkgs.lib.optionalAttrs pkgs.stdenv.hostPlatform.isLinux {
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
