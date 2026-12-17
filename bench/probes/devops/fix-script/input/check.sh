#!/usr/bin/env bash
set -euo pipefail
out="$(python3 script/mean.py 10 20 30)"
test "$out" = "20"
echo "check ok"
