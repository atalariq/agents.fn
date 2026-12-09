{
  description = "Agent harnesses, MCP servers, skills and workflow documentation";

  nixConfig = {
    extra-substituters = [
      "https://cache.nixos.org"
      "https://nix-community.cachix.org"
      # llm-agents packages (avi, codegraph, rtk, harness CLIs).
      "https://cache.numtide.com"
    ];
    extra-trusted-public-keys = [
      "cache.nixos.org-1:6NCHdD59X431o0gWypbMrAURkbJ16ZPMQFGspcDShjY="
      "nix-community.cachix.org-1:mB9FSh9qf2dCimDSUo8Zy7bkq5CX+/rkCWyvRCYg3Fs="
      "niks3.numtide.com-1:DTx8wZduET09hRmMtKdQDxNNthLQETkc/yaX7M4qK0g="
    ];
  };

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";
    home-manager = {
      url = "github:nix-community/home-manager/release-26.11";
      inputs.nixpkgs.follows = "nixpkgs";
    };
    # Harness versions come from this input, not from nixpkgs. Do not force it
    # to follow our nixpkgs: the package set is built for its own pin.
    llm-agents.url = "github:numtide/llm-agents.nix";
  };

  outputs =
    {
      self,
      nixpkgs,
      home-manager,
      llm-agents,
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
      module = import ./modules;
    in
    {
      homeManagerModules.default =
        {
          lib,
          ...
        }:
        {
          _module.args.agentsNixInputs = {
            inherit llm-agents;
          };
          imports = [ module ];
        };

      packages = forAllSystems (
        system:
        let
          pkgs = pkgsFor system;
          agents = llm-agents.packages.${system};
          # OpenCode splits config from state, so the package can seed a config
          # directory and still keep auth and sessions writable in the home.
          opencodeConfig = pkgs.runCommand "opencode-config" { } ''
            mkdir -p "$out"
            cp ${./modules/config/opencode/cli.json} "$out/cli.json"
            cp ${./modules/config/opencode/opencode.jsonc} "$out/opencode.jsonc"
            cp ${./modules/config/opencode/providers.json} "$out/providers.json"
            cp ${./modules/config/opencode/AGENTS.md} "$out/AGENTS.md"
          '';
          harness =
            args:
            import ./packages/harness.nix (
              {
                inherit pkgs;
                lib = nixpkgs.lib;
              }
              // args
            );
        in
        {
          default = agents.pi;
          pi = agents.pi;
          opencode = harness {
            name = "opencode";
            binary = "opencode2";
            package = agents.opencode2;
            seed = opencodeConfig;
          };
          codex = harness {
            name = "codex";
            binary = "codex";
            package = agents.codex;
          };
          claude = harness {
            name = "claude";
            binary = "claude";
            package = agents.claude-code;
          };
          herdr = pkgs.herdr;
          plannotator = agents.plannotator-tui;
          agents-doctor = pkgs.writeShellScriptBin "agents-doctor" (
            builtins.readFile ./scripts/agents-doctor.sh
          );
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
              just
              nixd
              nixfmt
              gitleaks
              # snapshot.py writes TOML with tomlkit; the shell must match the
              # agents-snapshot wrapper or `merge` refuses.
              (python3.withPackages (ps: [ ps.tomlkit ]))
            ];
          };
        }
      );

      checks = forAllSystems (
        system:
        let
          pkgs = pkgsFor system;
        in
        {
          module-eval =
            (home-manager.lib.homeManagerConfiguration {
              inherit pkgs;
              modules = [
                self.homeManagerModules.default
                {
                  home.username = "test";
                  home.homeDirectory = "/home/test";
                  home.stateVersion = "26.05";
                  agentsNix.core.enable = true;
                  agentsNix.skills.enable = true;
                  agentsNix.pi.enable = true;
                  agentsNix.opencode.enable = true;
                  agentsNix.codex.enable = true;
                  agentsNix.claude.enable = true;
                  agentsNix.antigravity.enable = true;
                }
              ];
            }).activationPackage;
        }
      );
    };
}
