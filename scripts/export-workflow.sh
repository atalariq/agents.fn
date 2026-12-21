#!/usr/bin/env bash
# Build the non-Nix copy of the workflow: skills, prompts, and the Pi config
# that does not need Nix. Secrets are never included.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
out=${1:-"$root/dist/workflow.tar.gz"}
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT

mkdir -p "$stage/workflow/pi/pi-blackhole" "$root/dist"
cp -R "$root/skills" "$stage/workflow/skills"
cp "$root/config/agents/GLOBAL.md" "$stage/workflow/pi/AGENTS.md"
cp "$root/config/pi/settings.json" "$stage/workflow/pi/settings.json"
cp "$root/config/pi/package.json" "$stage/workflow/pi/package.json"
cp "$root/config/pi/keybindings.json" "$stage/workflow/pi/keybindings.json"
cp "$root/config/pi/mcp-adapter.json" "$stage/workflow/pi/mcp-adapter.json"
cp "$root/config/pi/pi-blackhole/pi-blackhole-config.json" "$stage/workflow/pi/pi-blackhole/pi-blackhole-config.json"
cp "$root/config/pi/web-search.json" "$stage/workflow/pi/web-search.json"
cp "$root/config/pi/pi-fff.json" "$stage/workflow/pi/pi-fff.json"
cp -R "$root/config/pi/agents" "$stage/workflow/pi/agents"
cp -R "$root/config/pi/extensions" "$stage/workflow/pi/extensions"
cp -R "$root/config/pi/intercom" "$stage/workflow/pi/intercom"
cp -R "$root/config/pi/prompts" "$stage/workflow/pi/prompts"

cat > "$stage/workflow/INSTALL.md" <<'EOF'
# Workflow without Nix

1. Install Pi: `curl -fsSL https://pi.dev/install.sh | sh` (or the npm command for your OS).
2. Review `pi/settings.json` and copy the Pi resources into an agent directory; install the packages listed there with `pi install`.
3. Put `skills/` where your harness reads skills, or run `npx skills add atalariq/agents.fn`.
4. Authenticate each model provider with `/login`. Secrets are not part of this archive.
EOF

tar -czf "$out" -C "$stage" workflow
printf 'wrote %s\n' "$out"
