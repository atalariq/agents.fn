# Python

Load this when the change touches Python. The interpreter runs almost anything;
these are the rules that keep it readable and testable.

## Types

- Type hints on public functions, and on anything a caller could misread. A
  hint that lies is worse than none.
- `from __future__ import annotations` or quoted forward references, so hints do
  not run at import time.
- `dataclass` or `NamedTuple` over a dict with agreed keys. A dict's shape lives
  in someone's memory.

## Failure

- Never `except: pass`, and never `except Exception` without a re-raise or a
  reason. A swallowed exception is a bug that surfaces in a different module.
- Raise the specific error, and `raise ... from error` so the chain survives.
- Validate at the boundary once, then trust inside. Scattered defensive checks
  hide which layer is actually responsible.

## Shape

- No mutable default arguments. `def f(items=[])` shares one list across calls;
  use `None` and build inside.
- `pathlib.Path` over `os.path` string joining.
- `with` for every resource: files, sockets, locks, sessions.
- f-strings for formatting. `%` and `.format` are legacy unless the string is a
  template that must not be evaluated.
- `if __name__ == "__main__":` guard, and no work at import time.
- No `sys.path` manipulation to make an import work. Fix the package layout.

## Tests

- `pytest` unless the project already uses `unittest`. Do not add a runner.
- Fixtures over setup methods, and `tmp_path` over a real temp directory.
- A test that depends on ordering or on the network is not a unit test.

## Checks

`python3 -m pytest`, the project's linter (`ruff` if the tree already has it),
and the type checker if the project has one. Report the versions, because a
missing tool looks like a passing check.
