#!/usr/bin/env bash
# Resume the latest local handoff in another harness (agy, claude, codex, opencode, pi).
# Portable across hosts: reads only from the current repository's .local/handoff/.
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: scripts/handover.sh [--file <path>] [--dry-run] [agy|claude|codex|opencode|pi]

Reads a handoff file (default: .local/handoff/auto-limit.md if present, else
the newest .md file in .local/handoff/) and launches the chosen harness with a
handoff-read prompt.
EOF
}

file=""
dry_run=0
harness="agy"

while [ "$#" -gt 0 ]; do
  case "$1" in
    --file|-f)
      shift
      [ "$#" -gt 0 ] || { printf 'handover: --file requires a path\n' >&2; exit 2; }
      file="$1"
      ;;
    --dry-run|-n)
      dry_run=1
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    agy|claude|codex|opencode|pi)
      harness="$1"
      ;;
    *)
      printf 'handover: unknown argument: %s\n' "$1" >&2
      usage >&2
      exit 2
      ;;
  esac
  shift
done

repo_root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
handoff_dir="$repo_root/.local/handoff"

if [ -z "$file" ]; then
  if [ -f "$handoff_dir/auto-limit.md" ]; then
    file="$handoff_dir/auto-limit.md"
  elif [ -d "$handoff_dir" ]; then
    file="$(find "$handoff_dir" -maxdepth 1 -type f -name '*.md' -printf '%T@ %p\n' 2>/dev/null | sort -nr | head -n 1 | cut -d' ' -f2- || true)"
  fi
fi

if [ -z "$file" ] || [ ! -f "$file" ]; then
  printf 'handover: no handoff file found in %s\n' "$handoff_dir" >&2
  exit 1
fi

rel_file="$file"
case "$file" in
  "$repo_root"/*) rel_file="${file#"$repo_root"/}" ;;
esac

prompt="Read $rel_file using handoff-read, reconcile the repository and dirty working tree, and continue the next authorized action."

case "$harness" in
  agy)
    cmd=(agy "$prompt")
    ;;
  claude)
    cmd=(claude "$prompt")
    ;;
  codex)
    cmd=(codex "$prompt")
    ;;
  opencode)
    cmd=(opencode run "$prompt")
    ;;
  pi)
    cmd=(pi "$prompt")
    ;;
esac

if [ "$dry_run" -eq 1 ]; then
  printf '%q ' "${cmd[@]}"
  printf '\n'
  exit 0
fi

if ! command -v "${cmd[0]}" >/dev/null 2>&1; then
  printf 'handover: %s is not installed on PATH\n' "${cmd[0]}" >&2
  exit 127
fi

cd "$repo_root"
exec "${cmd[@]}"
