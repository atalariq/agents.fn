#!/usr/bin/env bash
# Report the state of the installed agent workflow. Read-only; exits 1 on a
# missing command or a missing required configuration file.
set -u

status=0
row() { printf '%-26s %s\n' "$1" "$2"; }

for bin in pi opencode codex claude aven rtk codegraph agent-browser; do
  if command -v "$bin" >/dev/null 2>&1; then
    row "$bin" "ok ($(command -v "$bin"))"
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
