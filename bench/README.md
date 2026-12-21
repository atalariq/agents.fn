# Model benchmark

`scripts/model-bench.py` runs the fixed probe corpus under
`bench/probes/<domain>/<slug>/` against candidate models and writes a dated
report under `bench/runs/`. The maintainer starts a run; nothing schedules it
and nothing edits model-router config.

## Running

From the repository root:

    python3 scripts/model-bench.py --list
    python3 scripts/model-bench.py --check-corpus
    python3 scripts/model-bench.py --dry-run --models opencode-go/deepseek-v4.1-flash:high --only writing
    python3 scripts/model-bench.py --models opencode-go/deepseek-v4.1-flash:high --budget 5

The flake's bench devShell supplies the pinned python3; probes need no browser,
Node, or ffmpeg:

    nix develop .#bench -c python3 scripts/model-bench.py --budget 5

Runs are parallel by default: `--jobs` defaults to `min(8, CPU count)`.
`--jobs 1` is fully sequential. With parallel jobs,
`--budget` stops new submissions once completed calls cross it; in-flight calls
(at most `--jobs`) finish and are recorded. Progress lines go to stderr; report
paths go to stdout.

For a faster screening pass use `--runs 1 --no-judge` (the intent probes
default to 3 runs), then rerun finalists with the default runs and judge.

`--models` accepts `provider/model[:thinking]`; bare specs get `--thinking`
(default `high`). When `--models` is omitted the runner asks
`pi --list-models opencode-go` and benchmarks only those candidates. OpenAI
models are never auto-discovered or auto-added: the comparison baseline is
`openai/gpt-6.1-terra:medium`, and it runs only when explicitly named in
`--models` (include it to get a baseline comparison). A real run requires
`--budget`; spending stops after the call that crosses it. `--judge` defaults
to `openai/gpt-6.2-sol:high`; the judge must not be one of the candidate
models, and `--no-judge` skips rubrics. `--timeout` defaults to 600 seconds
per pi call. `--only` takes a domain or a probe id, `--runs` overrides every
probe's run count, `--out-dir` defaults to `bench/runs`, and `--pi` selects the
pi executable. Tests point `--probes-dir` at a temporary tree.

## Probe directory

Each probe is data plus one check script:

- `probe.json`: `id` (`<domain>/<slug>`), `domain`, `label` (`constructed` or
  `real`), `source`, `prompt`, `input` (paths inside `input/`), `checks`
  (usually `check.py`), optional `rubric`, optional `runs`, optional
  `judge_artifacts`, optional `clipboard` (an image path inside `input/`).
- `prompt.md`: the user message passed to `pi -p`.
- `input/`: files copied into a fresh temporary workdir; the probe runs there.
- `clipboard` image: the runner copies it to a fresh
  `/tmp/pi-clipboard-<uuid>.png`, replaces `{{clipboard}}` in `prompt.md` with
  that path, and deletes it after the run.
- `check.py`: prints `{"checks":[{"name","pass","detail"}]}` to stdout and
  exits 0. It reads the workdir from `MB_WORKDIR`, final text from `MB_FINAL`,
  events from `MB_EVENTS`, the probe directory from `MB_PROBE_DIR`, the
  repository root from `MB_REPO`, and `MB_MODEL`/`MB_RUN`. `PYTHONPATH` contains
  the repository root so `from bench.lib import checks, pievents` works.
- `rubric.md`: optional bullet list; each bullet is a binary rubric item for
  the judge. Judge artifacts are read from `judge_artifacts` in the workdir.
  The creative probe writes a standalone `scene.svg`; open it directly in a
  browser, and the judge reads that file as its artifact.

The runner enforces `pi_exit`, `pi_response` (Pi's assistant stopReason and
errorMessage), and a global `no_leak` gate on every response, then adds the
probe's deterministic checks. `no_leak` covers mojibake, raw special tokens,
zero-width/control characters and hidden bidi/format characters, unbalanced
code fences, leaked clipboard temp paths (`pi-clipboard-<uuid>.<ext>`), and
non-Latin script or fullwidth/CJK punctuation leaked into Indonesian/English
answers (`leaked_script`). Gate pass means every check passed.
The judge never sees the model name and runs with `--no-tools`; a judge error is
recorded and never counts as a pass.

## Report

`bench/runs/<UTC>.json` and `.md` hold the timestamp, git revision, probe-set
hash, budget/spend, per-run checks, rubric items, cost from
`usage.cost.total`, domain summary with leak failures, and a suggestion. The
suggestion is only a recommendation: a leak failure disqualifies a model. Among
leak-free models, a candidate is eligible with zero gate failures and a rubric
score at least the baseline's; ties favour lower cost. A leaking baseline is
not kept. The runner never changes `config/`.

## Files

- `bench/probes/` — sanitized constructed probes; no private paths or session
  data.
- `bench/lib/pievents.py` — JSON event parsing (final text, mutating calls,
  cost).
- `bench/lib/checks.py` — leak scan, `periksa.py` wrapper, token/number helpers.
- `flake.nix` `devShells.bench` — pinned python3 for running the benchmark.
