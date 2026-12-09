#!/usr/bin/env bash
# Refuse to publish material that belongs to the private host checkout.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"

patterns=(
  'clairvoyant'
  'thinkpad-x13'
  'macmini-lab'
  'homelab-ts'
  'atalariq\.dev'
  '/home/atalariq'
  '/Users/praktikan'
  'dotfiles-pi'
  'sk-[A-Za-z0-9]{20,}'
  'xox[baprs]-'
  'ghp_[A-Za-z0-9]{20,}'
  'BEGIN (OPENSSH|RSA|AGE) PRIVATE KEY'
)

status=0
for pattern in "${patterns[@]}"; do
  if grep -rInE --exclude-dir=.git --exclude-dir=result --exclude=check-public.sh -- "$pattern" .; then
    printf 'public check: forbidden pattern matched: %s\n' "$pattern" >&2
    status=1
  fi
done

if ! command -v gitleaks >/dev/null 2>&1; then
  printf 'public check: gitleaks is required\n' >&2
  status=1
elif ! gitleaks dir . --config .gitleaks.toml --redact --no-banner; then
  status=1
fi

if [ ! -f LICENSE ]; then
  printf 'public check: LICENSE is missing\n' >&2
  status=1
fi

if [ "$status" -eq 0 ]; then
  printf 'public check: clean\n'
fi
exit "$status"
