# Fast checks before pushing. CI also builds the standalone Pi profile tests;
# the public guard is cheap to reproduce locally.
ci:
    #!/usr/bin/env bash
    set -euo pipefail
    python3 scripts/check-skills.py
    python3 scripts/build-skill-bundles.py
    nix flake check --no-build --all-systems --quiet
    git ls-files -z -- flake.nix 'modules/*.nix' 'packages/*.nix' 'config/*.nix' | xargs -0 nix fmt --quiet -- --check
    ./scripts/check-public.sh

# Configuration and skill guards.
test:
    bash tests/test_skill_bundles.sh
    bash tests/test_skill_paths.sh
    bash tests/test_proof_runner.sh
    bash tests/test_skill_tools.sh
    bash tests/test_sync_wiki.sh
    bash tests/test_agents_doctor.sh
    bash tests/test_modular_configs.sh
    bash tests/test_harness_sync.sh
    bash tests/test_env_sync.sh
    bash tests/test_package_updates.sh
    bash tests/test_model_bench.sh
    python3 tests/test_agent_retry.py
    python3 tests/test_xmsg_federation.py
    python3 tests/test_eval_pi_loop.py
    python3 tests/test_eval_pi_loop_live.py
    python3 tests/test_rex_control_bridge.py
    python3 tests/test_rex_coordinator.py
    node --test tests/agent-retry.test.mjs tests/workhorse-guard.test.mjs tests/aven-context.test.mjs tests/local-extensions.test.mjs tests/pi-multi-skills.test.mjs tests/limit-handoff.test.mjs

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

# Publish README and docs to the GitHub wiki, generated from the docs.
wiki:
    python3 scripts/sync-wiki.py

# Build the non-Nix archive for a machine without this repository.
export-workflow:
    ./scripts/export-workflow.sh
