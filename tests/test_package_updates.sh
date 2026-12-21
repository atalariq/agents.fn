#!/usr/bin/env bash
# Behaviour tests for scripts/update-packages.py against a throwaway fixture.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$here/.."

( cd "$root" && python3 - <<'PY'
import re
import runpy
import shutil
import tempfile
from pathlib import Path

m = runpy.run_path("scripts/update-packages.py")
version_is_newer = m["version_is_newer"]
parse_recipe = m["parse_recipe"]
resolve_url = m["resolve_url"]
check_updates = m["check_updates"]

assert version_is_newer("0.1.21", "0.1.9")
assert version_is_newer("0.10.0", "0.9.99")
assert not version_is_newer("0.1.21", "0.1.21")
assert not version_is_newer("0.1.9", "0.1.21")

codex = parse_recipe(Path("packages/codex.nix"))
assert re.fullmatch(r"\d+\.\d+\.\d+", codex.version), codex.version
codex_url = resolve_url(codex.pairs[0][1], codex.variables, "9.9.9")
assert "rust-v9.9.9" in codex_url and "codex-x86_64" in codex_url
agy = parse_recipe(Path("packages/antigravity-cli.nix"))
assert re.fullmatch(r"\d+(?:\.\d+)+", agy.version), agy.version
assert len(agy.pairs) == 2
herdr = parse_recipe(Path("packages/herdr-core.nix"))
herdr_url = resolve_url(herdr.pairs[0][1], herdr.variables, "9.9.9")
assert herdr_url == "https://releases.herdr.dev/core/9.9.9/herdr-core-linux-x86_64.tar.gz"

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "packages").mkdir()
    shutil.copy2("packages/codex.nix", root / "packages/codex.nix")
    calls = []

    def latest(_recipe):
        return "0.999.0"

    def prefetch(url):
        calls.append(url)
        return "sha256-" + ("A" * 43) + "="

    code, summary = check_updates(root, latest, prefetch, write=False)
    assert code == 0
    assert all("update available" in row for row in summary if "codex" in row)
    assert calls == [], calls
    assert (root / "packages/codex.nix").read_text() == Path("packages/codex.nix").read_text()

    code, summary = check_updates(root, latest, prefetch, write=True)
    assert code == 0
    assert len(calls) == 2 and all("rust-v0.999.0" in url for url in calls)
    text = (root / "packages/codex.nix").read_text()
    assert 'version = "0.999.0";' in text
    assert text.count('hash = "sha256-' + ("A" * 43) + '=";') == 2

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "packages").mkdir()
    shutil.copy2("packages/aven.nix", root / "packages/aven.nix")
    before = (root / "packages/aven.nix").read_text()
    code, summary = check_updates(
        root,
        lambda _recipe: "0.999.0",
        lambda url: (_ for _ in ()).throw(AssertionError("prefetch must not run")),
        write=True,
    )
    assert code == 0
    assert all("manual update" in row for row in summary if "aven" in row)
    assert (root / "packages/aven.nix").read_text() == before

print("package update tests: ok")
PY
)
