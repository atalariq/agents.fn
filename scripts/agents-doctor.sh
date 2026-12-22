#!/usr/bin/env bash
# Report the state of the installed agent workflow. Read-only; exits 1 on a
# missing command or a missing required configuration file.
set -u

status=0
row() { printf '%-26s %s\n' "$1" "$2"; }

tool_version() {
  local line
  line="$("$1" --version 2>&1 | head -n 1 || true)"
  line="${line%$'\r'}"
  printf '%s' "${line:-version unknown}"
}

for bin in pi opencode codex claude agy aven rtk codegraph agent-browser anymd herdr-app hc; do
  if command -v "$bin" >/dev/null 2>&1; then
    row "$bin" "ok ($(tool_version "$bin")) $(command -v "$bin")"
  else
    row "$bin" "missing"
    status=1
  fi
done

agent_dir="${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}"

for file in settings.json AGENTS.md; do
  if [ -f "$agent_dir/$file" ]; then
    row "$file" "ok"
  else
    row "$file" "missing"
    status=1
  fi
done

if [ -e "$HOME/.pi-lens/bin/marksman" ]; then
  row "lens marksman" "managed binary present; remove it so PATH wins"
  status=1
else
  row "lens marksman" "ok"
fi

exit "$status"
