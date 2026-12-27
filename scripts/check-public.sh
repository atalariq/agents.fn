#!/usr/bin/env bash
# Refuse to publish material that belongs to the private host checkout.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"

if ! command -v git >/dev/null 2>&1; then
  printf 'public check: git is required\n' >&2
  exit 1
fi

patterns=(
  'clairvoyant'
  'thinkpad-x13'
  'sibyl'
  'macmini-lab'
  'homelab-ts'
  'atalariq\.dev'
  '/home/atalariq'
  '/Users/praktikan'
  'dotfiles-pi'
  '"deviceId"[[:space:]]*:'
  'sk-[A-Za-z0-9]{20,}'
  'xox[baprs]-'
  'ghp_[A-Za-z0-9]{20,}'
  'BEGIN (OPENSSH|RSA|AGE) PRIVATE KEY'
)

status=0

# Scan what Git would publish, not the whole working tree: a live host links
# ~/.pi/agent and ~/.pi-lens into this checkout, so session logs and auth
# tokens sit here while staying ignored. Copying tracked files keeps the guard
# honest about uncommitted edits without failing on runtime state.
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
scanned=0
while IFS= read -r -d '' f; do
  # An unstaged deletion is still in the index; it will not be published.
  [ -e "$f" ] || continue
  mkdir -p "$tmp/$(dirname "$f")"
  cp -a -- "$f" "$tmp/$f"
  scanned=$((scanned + 1))
done < <(git ls-files -z)

# Pre-push mode scans the outgoing commit trees too: an unstaged deletion
# must not hide a tracked file that the commit being pushed still contains.
if [ -n "${PI_CHECK_PUBLIC_REFS:-}" ]; then
  while read -r local_ref local_sha remote_ref remote_sha; do
    : "$local_ref" "$remote_ref" "$remote_sha"
    [ -n "$local_sha" ] || continue
    case "$local_sha" in 0000000000000000000000000000000000000000) continue;; esac
    while IFS= read -r -d '' f; do
      mkdir -p "$tmp/commits/$local_sha/$(dirname "$f")"
      git show "$local_sha:$f" > "$tmp/commits/$local_sha/$f"
    done < <(git ls-tree -r -z --name-only "$local_sha")
  done <<< "$PI_CHECK_PUBLIC_REFS"
fi

# An empty scan would pass every pattern check; treat it as a failure instead.
if [ "$scanned" -eq 0 ]; then
  printf 'public check: git listed no tracked files to scan\n' >&2
  exit 1
fi

for pattern in "${patterns[@]}"; do
  if grep -rInE --exclude=check-public.sh -- "$pattern" "$tmp"; then
    printf 'public check: forbidden pattern matched: %s\n' "$pattern" >&2
    status=1
  fi
done

# The guard runs from a plain shell too, so it borrows gitleaks through Nix
# when the dev shell is not active. The CI workflow does the same.
if command -v gitleaks >/dev/null 2>&1; then
  if ! gitleaks dir "$tmp" --config .gitleaks.toml --redact --no-banner; then
    status=1
  fi
elif command -v nix >/dev/null 2>&1; then
  if ! nix run nixpkgs#gitleaks -- dir "$tmp" --config .gitleaks.toml --redact --no-banner; then
    status=1
  fi
else
  printf 'public check: gitleaks is required\n' >&2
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
