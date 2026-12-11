#!/usr/bin/env bash
# Build the non-Nix copy of the workflow: skills, prompts, snippets, and the
# Pi settings that do not need Nix. Secrets are never included.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
out=${1:-"$root/dist/workflow.tar.gz"}
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT

mkdir -p "$stage/workflow/pi" "$root/dist"
cp -R "$root/skills" "$stage/workflow/skills"
cp "$root/modules/config/agents/GLOBAL.md" "$stage/workflow/pi/AGENTS.md"
cp "$root/modules/config/pi/settings.json" "$stage/workflow/pi/settings.json"
cp "$root/modules/config/pi/model-router.json" "$stage/workflow/pi/model-router.json"
cp "$root/modules/config/pi/package.json" "$stage/workflow/pi/package.json"
cp "$root/modules/config/pi/keybindings.json" "$stage/workflow/pi/keybindings.json"
cp -R "$root/modules/config/pi/themes" "$stage/workflow/pi/themes"
cp -R "$root/modules/config/pi/prompts" "$stage/workflow/pi/prompts"
cp -R "$root/modules/config/pi/snippets" "$stage/workflow/pi/snippets"

cat > "$stage/workflow/INSTALL.md" <<'EOF'
# Workflow without Nix

1. Install Pi: `curl -fsSL https://pi.dev/install.sh | sh` (or the npm command for your OS).
2. Copy `pi/*` into `~/.pi/agent/`, and install the packages listed in `pi/settings.json` with `pi install`.
3. Put `skills/` where your harness reads skills, or run `npx skills add atalariq/agents.fn`.
4. Authenticate each model provider with `/login`. Secrets are not part of this archive.
EOF

tar -czf "$out" -C "$stage" workflow
printf 'wrote %s\n' "$out"
