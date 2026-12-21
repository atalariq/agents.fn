# Evaluate routing and compaction offline

This check uses a synthetic session, not a transcript from a real project. It
exercises `/blackhole` through Pi RPC with an isolated agent directory and home,
no credentials, no other discovered extensions, and observational memory off.
Use a trusted, installed pi-blackhole extension; the supplied file is executed.

From the repository root in fish:

```fish
python3 scripts/eval-pi-loop.py --extension ~/.pi/agent/npm/node_modules/pi-blackhole/dist/index.js
```

Supply a different extension path if your Pi installation puts the package
elsewhere. `--pi` selects a different Pi executable and `--timeout` sets the
RPC deadline in seconds. The script prints JSON and exits 0 when all synthetic
facts are present in the compaction summary or retained user messages and the
old history was cut and shortened; it exits 1 for failed checks and 2 for setup
or compaction errors. It confirms that the session contains a Blackhole
compaction entry; old raw history before the cut does not count. The evaluator
rejects context edits and new conversation entries after compaction rather than
trying to reconstruct their effects. Character counts cover the synthetic user
text and summary, not total provider tokens. It does
not save a report or touch your Pi session.

Run the offline routing and evaluator checks with:

```fish
python3 tests/test_eval_pi_loop.py
python3 tests/test_eval_pi_loop_live.py
node --test tests/loop-routing.test.mjs
```

The routing test calls the router with a mocked registry and no classifier: it
checks a planning-to-approval-to-review sequence and a failed-edit continuation.
A router phase is not authorization to edit. The compaction check only matches
exact strings in synthetic context. These tests do not run a model, check agent
compliance or recall, exercise observational-memory workers, compare Pi's native
compaction, or measure cost.

## Small live smoke test

This optional check makes paid model calls. It uses a temporary session and
agent directory, symlinks the local Pi auth and model store when present, and
disables tools and observational memory by default. It compacts a synthetic
brief with `/blackhole`, then asks the model to recall six facts and to respect
a restriction from the brief. Use a separately approved model budget:

```fish
python3 scripts/eval-pi-loop-live.py --extension ~/.pi/agent/npm/node_modules/pi-blackhole/dist/index.js --model opencode-go/deepseek-v4.1-flash:low
```

`--pi` selects the executable and `--timeout` bounds each model turn. The command
prints JSON and exits 0 only when there is one Blackhole compaction, the summary
keeps all six facts, the first answer recalls them, and the second answer is
`NO`. Run on 2026-12-21 with `opencode-go/deepseek-v4.1-flash:low`, all four
checks passed with two model turns and a reported cost of about $0.0008.

Add `--memory` to enable the observational-memory observer and `--tools` to
enable `read`, `edit`, and `write` against the temporary workspace:

```fish
python3 scripts/eval-pi-loop-live.py --extension ~/.pi/agent/npm/node_modules/pi-blackhole/dist/index.js --model opencode-go/deepseek-v4.1-flash:low --memory --tools
```

With `--memory`, the script runs one warm-up turn, waits for an observer batch in
the isolated pending file, then flushes it through `/blackhole`. With `--tools`,
it asks the model to read `sample.json`, change only its `status` field to
`done`, and leave `protected.json` untouched. Run on 2026-12-21 with the same
model, all nine checks passed: one compaction, six facts in the summary, correct
recall and restriction answer, `read` and `edit` calls with no errors,
`sample.json` updated, `protected.json` unchanged, one observation batch
observed, and one `om.` batch flushed. Reported cost was about $0.0020. The
memory run raises the reflector threshold, so it covers the observer and flush
path, not reflector, dropper, or semantic accuracy of worker notes. This is a
smoke test, not proof of real-task compliance.
