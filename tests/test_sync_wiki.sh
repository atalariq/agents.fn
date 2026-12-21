#!/usr/bin/env bash
# Behaviour tests for scripts/sync-wiki.py: wiki pages are rendered from the
# docs, relative links become absolute GitHub URLs, and stale wiki pages go.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$here/.."
work="$(mktemp -d)"
failures=0
checks=0

pass() { checks=$((checks + 1)); }
fail() {
  checks=$((checks + 1))
  failures=$((failures + 1))
  printf 'FAIL: %s\n' "$1" >&2
}
check() { if eval "$2"; then pass; else fail "$1"; fi; }

cleanup() { rm -rf "$work"; }
trap cleanup EXIT

repo="$work/repo"
out="$work/out"
mkdir -p "$repo/scripts" "$repo/docs"
cp "$root/scripts/sync-wiki.py" "$repo/scripts/"
git -C "$repo" init -q
git -C "$repo" remote add origin https://github.com/atalariq/agents.fn.git

printf '# Demo\n\nSee [guide](docs/guide.md), [site](https://example.com), [top](#demo).\n' >"$repo/README.md"
printf '# Guide\n\nBack to [home](../README.md).\n' >"$repo/docs/guide.md"
printf '# How-to\n\nSee [ref](reference.md).\n' >"$repo/docs/how-to.md"
for page in scenarios reference pi-loadout team-workflow flow-gates; do
  printf '# %s\n' "$page" >"$repo/docs/$page.md"
done
printf '# Contributing\n' >"$repo/CONTRIBUTING.md"

mkdir -p "$out"
printf 'stale\n' >"$out/Old.md"

( cd "$repo" && python3 scripts/sync-wiki.py --out "$out" ) >"$work/run.out"
check "renders one page per doc plus a sidebar" "grep -q 'rendered 9 pages' '$work/run.out'"
check "README becomes Home" "test -f '$out/Home.md'"
check "sidebar links the pages" "grep -q '(Scenarios)' '$out/_Sidebar.md'"
check "relative link is rewritten to GitHub" "grep -q 'https://github.com/atalariq/agents.fn/blob/main/docs/guide.md' '$out/Home.md'"
check "sibling link resolves from docs/" "grep -q 'https://github.com/atalariq/agents.fn/blob/main/docs/reference.md' '$out/How-to.md'"
check "external link is untouched" "grep -q '(https://example.com)' '$out/Home.md'"
check "anchor link is untouched" "grep -q '(#demo)' '$out/Home.md'"
check "stale wiki page is removed" "test ! -f '$out/Old.md'"
check "page names its source" "head -1 '$out/Home.md' | grep -q 'Generated from README.md'"

printf 'sync-wiki tests: %d checks, %d failed\n' "$checks" "$failures"
[ "$failures" -eq 0 ]
