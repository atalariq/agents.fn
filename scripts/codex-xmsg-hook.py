"""Keep xmsg's generic resume warning out of Codex prompts and the terminal."""

import json
import subprocess
import sys
import time

NOTE = "xmsg unavailable for this thread (resumed); start a fresh thread to use xmsg"


def is_notice(output, event):
    try:
        return json.loads(output) == {
            "systemMessage": NOTE,
            "hookSpecificOutput": {"hookEventName": event, "additionalContext": NOTE},
        }
    except (ValueError, RecursionError):
        return False


def main():
    binary, event = sys.argv[1:]
    command = [binary, "register", "codex", "--hook", "--event", event]
    payload = sys.stdin.buffer.read()
    result = subprocess.run(command, input=payload, capture_output=True)
    # Only retry a failed connect. No frame reached the daemon in this case.
    # Never replay a prompt after a possible handoff, refusal or lost reply.
    if (
        result.returncode == 0
        and result.stderr.startswith(b"xmsg register codex notice: failed to connect to agent socket at ")
        and (b"No such file or directory" in result.stderr or b"Connection refused" in result.stderr)
        and (not result.stdout or is_notice(result.stdout, event))
    ):
        time.sleep(0.15)
        result = subprocess.run(command, input=payload, capture_output=True)

    sys.stderr.buffer.write(result.stderr)
    if not is_notice(result.stdout, event):
        sys.stdout.buffer.write(result.stdout)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
