import json
import sys
from pathlib import Path

try:
    data = json.loads(Path("config/service.json").read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as error:
    print("cannot read config/service.json:", error)
    sys.exit(1)
expected = {"host": "127.0.0.1", "port": 8080, "retries": 2, "timeout_ms": 1500}
if data != expected:
    print("mismatch:", data)
    sys.exit(1)
print("ok")
