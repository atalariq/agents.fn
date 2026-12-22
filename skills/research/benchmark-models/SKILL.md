---
name: benchmark-models
description: >-
  Benchmarks cheap opencode-go models against the baseline
  `openai/gpt-6.1-terra:medium` with the repository's fixed probe corpus, then
  writes a dated report with a recommendation. Use for "benchmark model murah",
  "coba model baru", "model baru mana yang lebih bagus", or when a new
  opencode-go model ships. OpenAI candidates and the baseline run only when
  explicitly listed in `--models`.
compatibility: Needs a working copy and a shell. A chat without tools can read this skill but cannot carry it out.
---

# Benchmark models

The maintainer starts this; it spends model quota. The corpus is fixed and
sanitized in `bench/probes/`; the comparison baseline is
`openai/gpt-6.1-terra:medium`.

1. **Confirm the run.** Name the candidate models and the `--budget` cap with
   the maintainer before calling a paid model. If candidates are omitted, the
   runner discovers opencode-go models from `pi --list-models opencode-go` and
   adds no OpenAI model. OpenAI candidates (including the
   `openai/gpt-6.1-terra:medium` baseline) run only when named explicitly in
   `--models`. Do not copy model names from `model-router/config.json` — some
   are stale.
2. **Run from the repository root.** Use the plain command, or the `bench`
   devShell for pinned python3:
   - `python3 scripts/model-bench.py --models <provider/model:high> --budget <N>`
   - `nix develop .#bench -c python3 scripts/model-bench.py --budget <N>`
   Run `python3 scripts/model-bench.py --list` and `--check-corpus` first if the
   corpus changed. Runs are parallel by default (`--jobs`). For a quick screen
   use `--runs 1 --no-judge` first, then rerun the finalists with the default
   runs and judge.
3. **Read the dated report** under `bench/runs/`: `<timestamp>.md` for the
   table and recommendation, `.json` for per-probe checks, rubric items, and
   cost. Gate failures outrank rubric scores; judge errors are not passes.
4. **Report the recommendation.** State the candidate, its gate results, rubric
   score, and cost against the baseline. Do not edit
   `config/pi/extensions/model-router/config.json` or any other config from the
   benchmark; a config change is a separate maintainer decision.

The creative probe writes a standalone `scene.svg`; open it directly in a
browser, and the judge reads that file as its artifact.

## Gotchas

- Model names in `model-router/config.json` can be stale; discover candidates
  from `pi --list-models opencode-go`.
- Gate failures outrank rubric scores, and judge errors are not passes.
- A benchmark run does not authorize a router or config change; that is a
  separate maintainer decision.
