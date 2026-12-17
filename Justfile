# Local mirror of .github/workflows/check.yml. Run before pushing: the CI
# failure that matters most (the public guard) is cheap to reproduce here.
ci:
    #!/usr/bin/env bash
    set -euo pipefail
    python3 scripts/check-skills.py
    python3 scripts/build-skill-bundles.py
    nix flake check --no-build --all-systems --quiet
    git ls-files -z -- flake.nix 'config/*.nix' | xargs -0 nix fmt --quiet -- --check
    ./scripts/check-public.sh

# Configuration and skill guards.
test:
    bash tests/test_skill_bundles.sh
    bash tests/test_skill_paths.sh
    bash tests/test_proof_runner.sh
    bash tests/test_skill_tools.sh
    bash tests/test_agents_doctor.sh
    bash tests/test_package_updates.sh
    bash tests/test_model_bench.sh
    node --test tests/model-router.test.mjs tests/aven-context.test.mjs

# The public guard alone. gitleaks comes from the dev shell, or from Nix when
# the shell is not active.
ci-public:
    ./scripts/check-public.sh

# Install the pre-push guard once per checkout.
hooks:
    git config core.hooksPath .githooks

# Report the installed workflow state without changing anything.
doctor:
    ./scripts/agents-doctor.sh

# Build the non-Nix archive for a machine without this repository.
export-workflow:
    ./scripts/export-workflow.sh
