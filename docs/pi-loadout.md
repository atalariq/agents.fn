# Pi loadout and promotion gates

These pins describe candidates, not packages to load. `modules/config/pi/settings.json` is the starter and package snapshot. Existing user settings stay writable. Do not install a monorepo or add a second provider for the same function.

## Plan

Start `/plan`, then press F2 before sending the first prompt to use free discussion. F2 does not change tool permissions. Use `grilling`, `ideation`, `decide`, or `writing-plans` as appropriate; the pinned Narumiruna 0.63.1 still requires both helpers and starts each new workflow in questionnaire mode.

Home Manager seeds `pi-plan-mode.json` only when absent. On an existing profile, back up the file privately and replace only `defaultPlanTools` with the reviewed list in `modules/config/pi/lib/pi-plan-mode.json`; start a new workflow because Narumiruna freezes its selection. The package's inspection veto also denies a broader resumed selection; restart rather than broadening the veto to match it. Activate `grep`, `find`, and `ls` via additive `defaultTools` entries if they are inactive in Pi.

Use literal inspection pipelines and `rg --no-config` when a local ripgrep config is set. Start Git inspection with `git --no-optional-locks --no-pager log --oneline -5`. Where Git has no configured filters or fsmonitor, `git --no-optional-locks --no-pager status -sb` can inspect the worktree. Use `--no-ext-diff --no-textconv` with `diff` and add `--cached` to avoid worktree filters. The veto also rejects Git configurations that enable lazy fetch. RTK stays off in Plan and on in Normal. The veto and Narumiruna govern Pi tool calls, not the operating system or trusted extension internals. Generic resource readers, Codegraph and web tools are not in the initial list; approve only exact read-only implementations after provenance and payload checks. No Aven, PTY, test runners or workflow tools in Plan.

## Candidate pins (inactive)

| Function | Candidate and decision |
| --- | --- |
| RTK | `MasuRii/pi-rtk-optimizer` at `d155d253cb2f1358e34e717d47a82ebccb08cb8e`; hold until Normal-only rewrite, Tirith and output fidelity match. |
| Browser | `pi-agent-browser-native@0.9.62`; hold pending navigation, snapshot, cancel and direct/deferred/nested enforcement in a local fixture. Replace only Pi MCP, with no session or cookie transfer. |
| Diagnostics | `pi-lens@4.5.3`; retain `@narumitw/pi-lsp@0.49.14` pending Rust dev-shell and non-Rust parity with no automatic fixes. |
| Statusline | `pi-open-tui@0.4.9` before `pi-starline@0.14.0`; retain native until Plan/F2, model/effort, repo, context, narrow resize, reload and headless work. No provider balance calls or unnecessary reasoning previews. |
| Plan feedback | Plannotator `0.18.1`, x86_64-musl; standalone first, bridge held pending session receipt, busy/resume and persistence. No posting, startup installer or `--gate`. |
| PTY | `pi-interactive-shell@0.18.0`; hold pending Normal-only takeover, cancel and cleanup and nested denial. |
| Text rewrite | `speak-like-you-eat@1.6.1`; hold pending manual `/slye`, exact cheap model without fallback and long Indonesian tables, numbers and code parity. |
| Subagents | Retain `@tintinweb/pi-subagents@0.26.3`. `pi-subagents@0.90.0` and `@gotgenes/pi-subagents@26.0.2` are alternatives, not additional providers; compare role/model/tool restrictions, provenance, cancellation and independent review. |
| Markdown | `pi-markdown-preview@0.29.2`; hold until one-shot local `/preview` passes with Pandoc/Chromium, `PI_MARKDOWN_PREVIEW_REGISTER_EXPORT_TOOL=0`, private cache and no unrequested network traffic. No watchers, Live/Working/REPL, PDF or sharing. |
| Repo tours | `pi-compass@0.2.2`; hold since its Pi peer is `^0.74.0` and Codegraph/Explore already cover navigation. MattDevy Blueprint, Red-Green, Simplify, Code Review and Continuous Learning duplicate skills or add implicit provider or memory behavior. |
| Dictation | `@juicesharp/rpiv-voice@2.16.0`; hold, no microphone or model download in this wave. No `rpiv-setup`; args runs shell substitution, and question/todo/web/advisor/btw overlap existing paths. |
| Workflow runners | `@juicesharp/rpiv-workflow@2.16.0` (typed skill pipeline) and `@quintinshaw/pi-dynamic-workflows@3.15.3` (keyword-triggered by default, child execution/resume) are comparison only. No live account smoke test. |
| Permissions and CI | `@gotgenes/pi-permission-system@46.1.1` is a future per-role comparison, not another gate. `@gotgenes/pi-github-tools@6.1.1` mixes reads with mutation; retain existing GitHub route. No gotgenes model judge, autoformat, ColGrep, session-tools or nocd. |
| Memory | `pi-hermes-memory@0.11.0`; hold because it indexes sessions and uses SQLite native dependencies. No imports, native rebuilds or private transcripts. |
| External models | `pi-freeflow@1.45.0` and `pi-advisor@0.3.0` (`79eff8e324e3c22ec0ea66d9b723285fa692ae8c`); mock only in a synthetic/public profile without personal auth, history, MCP or repo context. Freeflow direct without relay/pool/retry/fallback; Advisor manual exact `openai/gpt-6.2-sol` medium without probing. |

Before promotion, record the tarball integrity, license, entry point, Pi compatibility, lifecycle and startup effects. Record the fixture separately from the built and active runtime. To roll back a promotion, restore the replaced provider's exact wiring and remove only the promoted provider; do not restore unrelated settings.
