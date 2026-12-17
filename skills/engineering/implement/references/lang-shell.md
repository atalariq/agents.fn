# Shell

Load this when the change touches a shell script. Shell is the language where a
typo is a silent no-op, so the strictness rules are not style.

## Strictness

- `set -euo pipefail` at the top of every bash script. Without `-u` a typo'd
  variable is empty; without `pipefail` a failing stage in a pipeline is hidden
  by the last command's success.
- `#!/usr/bin/env bash` when the script uses arrays or `[[`: POSIX `sh` does not
  have them.
- `local` in every function variable. Otherwise a loop silently overwrites a
  global in the caller.

## Quoting and expansion

- Quote every expansion: `"$var"`, `"${array[@]}"`, `"$@"`. Unquoted is a word
  split waiting for a path with a space.
- `$(...)` over backticks. Nesting backticks is unreadable and error-prone.
- `[[ ]]` in bash, `[ ]` only in a script that must run under `sh`.
- `"${var:-default}"` states the fallback at the use site; a separate `if` is
  three lines that drift.

## Failure and cleanup

- `trap cleanup EXIT` for temporary directories, not a `rm` at the end that a
  `set -e` exit skips.
- `cd "$dir" || exit 1`. A failed `cd` with `set -e` is fine, but inside a
  command substitution or an `||` chain it is not.
- Check tools with `command -v name`, not `which name`. `which` is not POSIX and
  its exit code is not reliable.

## Output

- `printf` over `echo`. `echo` interprets `-n` and backslashes differently
  between shells.
- Errors to stderr, so a pipeline consumer does not receive them as data.
- No `ls` parsing. `for f in dir/*` or `find -print0` with `read -d ''`.

## Checks

`bash -n script.sh` parses without running. `shellcheck` if the project has it,
and report its version. For a POSIX script, `sh -n` instead of `bash -n`.
