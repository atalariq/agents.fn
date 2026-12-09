#!/usr/bin/env bash
# Report the state of the installed agent workflow. Read-only; exits 1 on a
# missing command or a setting that would silently break a session.
set -u

status=0
row() { printf '%-26s %s\n' "$1" "$2"; }

for bin in pi herdr plannotator-tui agents-snapshot marksman; do
  if command -v "$bin" >/dev/null 2>&1; then
    row "$bin" "ok ($(command -v "$bin"))"
  else
    row "$bin" "missing"
    status=1
  fi
done

agent_dir="${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}"

if [ -f "$agent_dir/model-router.json" ]; then
  row "model-router.json" "ok"
else
  row "model-router.json" "missing; run agents-snapshot push pi"
  status=1
fi

model=$(sed -n 's/.*"defaultModel"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$agent_dir/settings.json" 2>/dev/null | head -1)
if [ "$model" = "router/auto" ]; then
  row "defaultModel" "ok"
else
  row "defaultModel" "is '${model:-unset}', expected router/auto"
  status=1
fi

if [ -e "$HOME/.pi-lens/bin/marksman" ]; then
  row "lens marksman" "managed binary present; remove it so PATH wins"
  status=1
else
  row "lens marksman" "ok"
fi

exit "$status"
