#!/usr/bin/env bash
# Behavior tests for scripts/env-sync.sh:
# - Bitwarden mock item parsing (notes + custom fields) -> 0600 env.sh & env.fish
# - age pack -> unpack round-trip with ephemeral age identity (no plaintext left behind)
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$here/.."
script="$root/scripts/env-sync.sh"
work="$(mktemp -d)"
failures=0
checks=0

pass() { checks=$((checks + 1)); }
fail() {
  checks=$((checks + 1))
  failures=$((failures + 1))
  printf 'FAIL: %s\n' "$1" >&2
}

cleanup() { rm -rf "$work"; }
trap cleanup EXIT

# 1. Test Bitwarden sync with mock bw binary
mock_bin="$work/bin"
out_bw="$work/out-bw"
mkdir -p "$mock_bin"
cat >"$mock_bin/bw" <<'SH'
#!/usr/bin/env bash
if [ "${1:-}" = "get" ] && [ "${2:-}" = "item" ] && [ "${3:-}" = "agent-keys" ]; then
  cat <<'JSON'
{
  "notes": "# provider keys\nexport DEEPSEEK_API_KEY=\"sk-demo-123\"\nQUOTED_VAL='hello world'\nESCAPED_BACKSLASH=\"foo\\\\nbar\"",
  "fields": [
    {"name": "CONTEXT7_API_KEY", "value": "ctx-456"},
    {"name": "MULTILINE_TOKEN", "value": "line1=abc\nline2=def"}
  ]
}
JSON
  exit 0
fi
exit 1
SH
chmod +x "$mock_bin/bw"

if PATH="$mock_bin:$PATH" AGENTS_ENV_DIR="$out_bw" bash "$script" bw agent-keys >/dev/null; then
  pass
else
  fail "bw sync exits zero"
fi

if [ -f "$out_bw/env.sh" ] && [ -f "$out_bw/env.fish" ] \
  && [ "$(stat -c '%a' "$out_bw/env.sh")" = "600" ] \
  && [ "$(stat -c '%a' "$out_bw/env.fish")" = "600" ]; then
  pass
else
  fail "bw sync writes 0600 env.sh and env.fish"
fi

if bash -c "source '$out_bw/env.sh' && [ \"\$DEEPSEEK_API_KEY\" = 'sk-demo-123' ] && [ \"\$CONTEXT7_API_KEY\" = 'ctx-456' ] && [ \"\$ESCAPED_BACKSLASH\" = 'foo\\nbar' ] && [ \"\$MULTILINE_TOKEN\" = \$'line1=abc\nline2=def' ]"; then
  pass
else
  fail "generated env.sh exports expected values"
fi

if grep -Fq "set -gx DEEPSEEK_API_KEY 'sk-demo-123'" "$out_bw/env.fish" \
  && grep -Fq "set -gx CONTEXT7_API_KEY 'ctx-456'" "$out_bw/env.fish"; then
  pass
else
  fail "generated env.fish sets expected fish variables"
fi

# 2. Test age pack -> unpack round-trip when age + age-keygen are installed
if command -v age >/dev/null 2>&1 && command -v age-keygen >/dev/null 2>&1; then
  key="$work/id.txt"
  age-keygen -o "$key" >/dev/null 2>&1
  pub="$(age-keygen -y "$key")"
  src="$work/sample.env"
  enc="$work/sample.env.age"
  out_age="$work/out-age"
  cat >"$src" <<'ENV'
# local dotenv
DEEPSEEK_API_KEY=sk-pack-test
OPENROUTER_API_KEY="or-secret-val"
ENV

  if bash "$script" pack "$src" "$enc" --recipient "$pub" >/dev/null \
    && [ "$(stat -c '%a' "$enc")" = "600" ] \
    && ! grep -Fq "sk-pack-test" "$enc"; then
    pass
  else
    fail "age pack encrypts .env with 0600 mode and hides plaintext"
  fi

  if AGENTS_ENV_DIR="$out_age" bash "$script" unpack "$enc" --identity "$key" >/dev/null \
    && bash -c "source '$out_age/env.sh' && [ \"\$DEEPSEEK_API_KEY\" = 'sk-pack-test' ] && [ \"\$OPENROUTER_API_KEY\" = 'or-secret-val' ]"; then
    pass
  else
    fail "age unpack decrypts directly to usable 0600 env files"
  fi
fi

printf 'env-sync tests: %d checks, %d failed\n' "$checks" "$failures"
[ "$failures" -eq 0 ]
