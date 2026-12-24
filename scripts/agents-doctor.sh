#!/usr/bin/env bash
# Report the state of the installed agent workflow. Read-only.
#
# Default mode is modular: exits 0 when at least one harness is installed and
# its checks pass, reporting absent harnesses and optional integrations
# (xmsg, rex) without failing. Pass --strict to require the full suite, or
# --harness <name> (repeatable) to require specific harnesses.
set -u

strict=0
required_harnesses=()

usage() {
  cat <<'EOF'
Usage: agents-doctor [--strict] [--harness <name>]...

Checks installed harnesses, shared workflow tools, and optional integrations
(xmsg, rex). In default modular mode, uninstalled harnesses and optional tools
are reported without failing; at least one harness must be installed and any
installed harness must pass its local config checks.
EOF
}

is_known_harness() {
  case "$1" in
    pi|opencode|codex|claude|agy) return 0 ;;
    *) return 1 ;;
  esac
}

is_required_harness() {
  local target="$1" item
  for item in "${required_harnesses[@]}"; do
    if [ "$item" = "$target" ]; then
      return 0
    fi
  done
  return 1
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --strict)
      strict=1
      shift
      ;;
    --harness)
      if [ "$#" -lt 2 ] || ! is_known_harness "$2"; then
        printf 'agents-doctor: --harness expects one of: pi opencode codex claude agy\n' >&2
        exit 2
      fi
      required_harnesses+=("$2")
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      printf 'agents-doctor: unknown option: %s\n' "$1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

status=0
installed_harnesses=0
pi_installed=0
row() { printf '%-26s %s\n' "$1" "$2"; }

tool_version() {
  local line
  if [ "$1" = "rex" ]; then
    line="$("$1" version 2>&1 | head -n 1 || true)"
  else
    line="$("$1" --version 2>&1 | head -n 1 || true)"
  fi
  line="${line%$'\r'}"
  printf '%s' "${line:-version unknown}"
}

for bin in pi opencode codex claude agy; do
  if command -v "$bin" >/dev/null 2>&1; then
    row "$bin" "ok ($(tool_version "$bin")) $(command -v "$bin")"
    installed_harnesses=$((installed_harnesses + 1))
    if [ "$bin" = "pi" ]; then
      pi_installed=1
    fi
  elif [ "$strict" -eq 1 ] || is_required_harness "$bin"; then
    row "$bin" "missing"
    status=1
  else
    row "$bin" "not installed (optional)"
  fi
done

if [ "$installed_harnesses" -eq 0 ]; then
  row "harnesses" "none installed"
  status=1
fi

for bin in aven rtk codegraph agent-browser anymd; do
  if command -v "$bin" >/dev/null 2>&1; then
    row "$bin" "ok ($(tool_version "$bin")) $(command -v "$bin")"
  elif [ "$strict" -eq 1 ]; then
    row "$bin" "missing"
    status=1
  else
    row "$bin" "not installed (optional)"
  fi
done

for bin in xmsg rex; do
  if command -v "$bin" >/dev/null 2>&1; then
    row "$bin" "ok ($(tool_version "$bin")) $(command -v "$bin")"
  else
    row "$bin" "not installed (optional)"
  fi
done

if [ "$pi_installed" -eq 1 ] || is_required_harness "pi"; then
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
fi

exit "$status"
