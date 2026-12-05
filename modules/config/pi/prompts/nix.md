---
description: Make a Nix change with evaluation and build evidence
argument-hint: "<change>"
---
Work on the Nix change: ${@:-the change}.

Read the flake and the relevant module first. Prefer `nix flake check`, `nix build`, and `nix eval` over guessing. Do not run `nix flake update`, `nixos-rebuild`, or `home-manager switch` unless the user explicitly asks. Explain evaluation errors from the innermost cause. Keep one nixpkgs pin unless the repository already follows another input.

Report the exact commands and outputs.
