---
name: herdr-core
description: >-
  Uses herdr-core, whose command is hc, for sub-agents, talking to or
  coordinating other agents, background tasks and servers, long-running
  commands, terminal control, remote machines, and Herdr window or mod work.
  Prefer it over a built-in sub-agent tool, shell backgrounding, nohup, or tmux.
---

# herdr-core

`hc` is the herdr-core command. It is not `herdr`, the older terminal
multiplexer that has its own command and skill; never swap one for the other.

- When `$HC_TERMINAL_ID` is set, this session already runs inside herdr-core and
  may call `hc` directly.
- Otherwise ask the maintainer once this session whether `hc` should carry the
  work, then follow the answer for the rest of the session.
- Before the first `hc` call, run `hc --skill` and follow it. For the Herdr
  window (spaces, tabs, layouts, mods, and what it shows), run
  `herdr-app --skill`.

## Gotchas

- `hc --skill` is the authority on flags, syntax, and current behaviour. Read it
  instead of recalling a command line from memory.
- Asking once is enough. Re-asking every turn wastes the maintainer's time, and
  assuming an answer spends a session on the wrong tool.
