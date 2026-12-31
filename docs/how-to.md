# How to choose a path

Start here. Facts, skill groups, and commands live in
[reference.md](reference.md); the Pi loadout and its extension playbooks live
in [pi-loadout.md](pi-loadout.md). Concrete use cases with example prompts live
in [scenarios.md](scenarios.md).

## When to use a skill

In Pi, run `/skill:<name>` (or mention `$<name>` in prose). `ship`, `retro`,
and `card-approve` are manual-only: the model never starts them. `ship` and
`retro` wait for explicit user invocation; `card-approve` waits for the Anki
collection owner to approve the generated deck.

### Before committing to work

| Skill | When to use |
| --- | --- |
| `propose` | An idea you are about to commit to; challenge it before building. |
| `decide` | Two or more named options need a trade-off and a pick. |
| `grilling` | A branching request has open decisions; settle them without losing the main question. |
| `triage` | A task, issue, or message needs scope, acceptance, readiness. |
| `research` | A question needs a cited note from primary sources. |
| `source-audit` | Pasted or linked content needs a reliability audit. |
| `product-brief` | A product idea needs a fundable brief (problem, wedge, pricing, GTM). |
| `product-discovery` | A problem needs user interviews, validation, synthesis or prioritization before a brief. |
| `adopt-skill` | An external skill should be compared against this library. |
| `benchmark-models` | Cheap `opencode-go` models need a dated, evidence-backed comparison against the baseline. |

### Before editing

| Skill | When to use |
| --- | --- |
| `writing-plans` | Settled decisions need the one plan a cheaper builder can follow. |
| `to-spec` | A team or several writers/slices need the decision record and tickets. |
| `review-plan` | A plan needs a stranger's build-readiness review. |
| `architect` | Boundaries or interfaces need an ADR. |
| `pre-mortem` | An agreed plan needs failure modes before execution. |
| `orchestrate` | Agreed work needs lanes and writers without file collisions. |

### Change, prove, review

| Skill | When to use |
| --- | --- |
| `implement` | An agreed brief or small clear change: make the smallest safe edit. |
| `tdd` | Behavior should be driven by a failing test first. |
| `diagnose` | An observed failure needs reproduction and a root cause. |
| `deslop` | A diff carries AI-generated noise; clean it without changing behavior. |
| `ux-design` | A flow, IA, wireframe, research plan or validation needs to be designed before visual UI. |
| `design-ui` | A page, screen, or flow needs a design before code. |
| `verify` | A diff needs acceptance evidence from real entry points. |
| `review-diff` | A patch needs severity-ranked findings against its base and plan; a whole repo can get a ranked read-only audit. |
| `make-pr-easy-to-review` | A branch/PR needs a diff map and a clearer commit story. |

### Release, handoff, study, write

| Skill | When to use |
| --- | --- |
| `ship` | Manual. Resume an approved request at its first unfinished step through verify, review, release prep, and handoff. |
| `handoff-write` | Worktree state, evidence, and next action must survive to another session. |
| `handoff-read` | Resuming from a handoff file or task note; reconcile before acting. |
| `retro` | Manual. Record a work item's outcome and one next-run improvement. |
| `standup` | An evidence-based standup report is requested. |
| `read-pdf` | A local PDF needs evidence extraction, including scans, tables, or formulas. |
| `distill` | A source should be learned by questions and written into a note. |
| `card`, `card-approve` | `card` updates the vault's AnkiOps deck from a note; `card-approve` (manual) syncs the approved deck to Anki. |
| `explain` | A document needs a decision-ready digest, or an idea, code, or error needs explaining at one reader's level. |
| `prose-id` | New Indonesian prose across registers, with an optional evidence-based voice profile. |
| `prose-edit` | Existing prose needs to sound human; also READMEs, PR text, and commit messages. |
| `to-wa` | A passage becomes a WhatsApp message. |
| `writing-skills` | Authoring or reviewing a `SKILL.md`. |

## When to use a Pi feature

| Need | Use | Notes |
| --- | --- | --- |
| Default session model | `deepseek/deepseek-flash` (`thinking: high`) | Physical default; use `/model` and `/thinking` when switching models or reasoning effort. |
| Workhorse runtime guards | local `workhorse-guard.ts` | Zero tokens on healthy turns; blocks broad root/home traversal, appends bounded file excerpt on `edit` mismatch, and offloads >16 KiB tool outputs outside the repo. |
| Keep working until a condition is verified | `/goal [--cost N] [--time 8h] [--turns N] <condition>` (`/goal help`) | Local `goal-loop.ts`; pairs with tasklist; limits stop new work; Escape pauses. |
| Task list across compaction | `/tasks`, `alt+t`, `todo` tool | Local `tasklist.ts`; cleared after two untouched prompts; stays while a goal is set. |
| Talk to another session across harnesses (`pi`, `agy`, `claude`, `opencode`, `codex`) | `packages.xmsg` (`xmsg serve`) + modular overlays (`xmsg.ts`, `config/agy/plugins/xmsg/`, `mcp-xmsg.json`, `xmsg.toml`) | Cross-harness local Unix-socket bus (`sini/xmsg`); base harness configs remain standalone-safe when `xmsg` is omitted. Incoming `[xmsg]` envelopes wake Pi and route to `implement`. Portable handoffs stay in `.local/handoff/<slug>.md`. |
| Emergency zero-LLM handover on usage/rate limit | `/handover [slug] [--to <peer>] [--no-xmsg]` + `./scripts/handover.sh [agy\|claude\|codex\|opencode\|pi]` | Local `limit-handoff.ts`; auto-writes `.local/handoff/auto-limit.md` on settled quota/rate-limit errors, pings a live non-Pi `xmsg` peer when available, and resumes cleanly on any host. |
| Portable API keys across hosts | `./scripts/env-sync.sh bw <item>` or `pack`/`unpack` (`age`) | Writes `0600` `env.sh` + `env.fish` to `$XDG_STATE_HOME/agents-fn/`; supports Bitwarden sync or direct encrypted `.env.age` transfer (`scp`/`rex cp`) without storing secrets in Git. |
| Long-session compaction | `pi-blackhole`: `/blackhole`, `/blackhole-memory`, `/blackhole-recall` | Deterministic compaction and observational memory; workers use a cheap model. This does not replace cross-session memory search. See the [offline evaluation](pi-loop-evaluation.md). |
| Aven workspace state at session start | `aven-context` local extension | Injects the live `aven prime` tail (`## Local Conventions` onward) when open issues exist; skips child sessions, 5s timeout. |
| Multi-session names and transcripts | local `session-tools.ts`: `set_session_name`, `read_session`, `read_parent_session` | 7 tools; worth it only for multi-session/retro work. |
| Delegate work to native roles | `pi-subagents` (`subagent` tool, `/council`, …) | Roles: scout/researcher/implementer/reviewer/tester; limits in `config/pi/extensions/subagent/config.json`. |
| Web research and evidence | `pi-web-access` (`web_search`, `fetch_content`, `source_check`) | Primary-source checks. |
| Code navigation and diagnostics | `pi-lens` (LSP, lens tools, formatters) plus CodeGraph via `pi-mcp-adapter` | CodeGraph/Context7 come through MCP. |
| Browser verification | `pi-agent-browser-native` | Shared isolated browser profile. |
| UI | local `ui.ts` (`pi-open-tui` base) | Header/footer/editor/thinking peek/copy buttons and turn telemetry; compact call/result lines with `ctrl+o` full detail; config `open-tui.json`, command `/open-tui`. |
| Recap when returning | local `away.ts` | `/recap` on demand; automatic recap is opt-in with `"away": {"auto": true}`. |
| Next-prompt suggestion | local `next-prompt.ts` | Opt-in via `"nextPrompt": {"enabled": true}`; grey suggestion in the empty input; `Tab`/`→` accepts only a visible ghost; cancelled on shutdown. |
| Local analytics | local `analytics.ts` | `/analytics`: content-free JSONL metrics for cycles, tools, skills, models, provider reliability; existing history preserved. |
| Fast file/content search | `@ff-labs/pi-fff` | `override` mode replaces `grep`/`find` and adds `multi_grep`; config `config/pi/pi-fff.json` disables home scanning. |
| Review loop | `/review-start [focus]`, `/review-plan [focus]` | Local `review-loop/`; repeat review prompts until `No issues found.` or `/review-max`; `/review-fresh` strips prior iterations. |
| Guard | `/guard` | Local `guard.ts`; masks credentials before the model sees them and advises on destructive shell commands without blocking. |
| Heads-up | automatic | Local `heads-up.ts`; after tool-heavy tasks shows one overlooked risk; skips while a goal is active. |
| Slash command map | `docs/pi-loadout.md#slash-commands` | Built-in, local, and external slash commands with use cases. |
| Handoff brief template | `/implement-fresh [slug]` | Writes the brief to the project's documented private handoff location (here `.local/handoff/<slug>.md`, gitignored) and stops with the next command. |

## The loop

Decide, plan, build, prove, deliver. Repeat.

For a branching request: infer the goal, ask only decision-changing
questions, then plan (`writing-plans`) once decisions are settled. A small,
clear, authorized change goes straight to `implement`, then `verify`, then
`review-diff`. A handoff or release is a separate outcome from finishing the
change.

## Match the weight to the size

| Size | Plan | You are protecting |
| --- | --- | --- |
| One file, one writer, obvious outcome | none; go to `implement` or `tdd` | nothing a plan would add |
| Several files, one writer | `writing-plans` | the builder's understanding of intent |
| Several writers, or work in slices | `to-spec` (slices into tickets) | writers colliding on one file |
| Outcome still unclear | `grilling` then the plan | building the wrong thing well |
| Competition, deadline, someone else's brief | shortest plan that names the proof | the one thing that cannot be rushed |

Under time pressure, compress the plan and never the proof.

## Four habits that compound

**Start from a six-line brief.** Before a non-trivial request, write
`BRIEF.md` (or paste it as the first message):

```markdown
Goal: <the outcome, one sentence>
Reader: <who uses the result and what they already know>
Constraints: <hard limits: paths, versions, time, budget, voice>
Deliverable: <the exact file, PR, or message that comes back>
Done when: <a check someone else can run, e.g. `just test` passes and X shows Y>
Out of scope: <what to leave alone even if it looks wrong>
```

"Done when" is a command or an observation, not an adjective. If you cannot
write it, the request is still a `grilling` question.

**Rewind instead of correcting.** When the first answer misses, do not stack
corrections on top of it. Use `/rewind` (Claude Code) or the session tree
(Pi) to return to the first prompt, rewrite that prompt with what the miss
taught you, and run it again. The wrong turn leaves the context instead of
steering everything after it.

**Ask for three variants on design work.** For a layout, a name, an API shape,
or a paragraph, ask for three deliberately different versions and pick or
merge. One draft anchors you; three show you the space.

**Audit the instructions after a miss.** When an agent could not find a
file, a command, or a convention, ask it: "Why couldn't you find X? What
would have told you?" Put the answer into the nearest `CLAUDE.md` or
`AGENTS.md` as one line, or delete the stale line that misled it.

## Three common routes

| Making | Chain |
| --- | --- |
| Thesis, paper, coursework | `propose`/`grilling` → `research`/`source-audit` → `architect` → `writing-plans` → `prose-id` → `review-plan` → `prose-edit` |
| Product or business | `propose`/`decide` → `triage`/`writing-plans` → `implement`/`tdd` → `verify` → `review-diff` → `ship` |
| Content | `research`/`source-audit` → `propose` → `prose-id`/`prose-edit` → `to-wa` → `retro` |

## Lightweight team pilot

When you join a project, its existing rules, tracker, and review process win,
and artifacts live where the project already keeps them. In a new project, one
shared page is enough. For every case, name the outcome, one owner, the
reviewer, the proof, and the next decision; skip any ceremony that does not
change one of those.

| Context | Pilot | Proof of done |
| --- | --- | --- |
| Competition / hackathon | Start from the judging rubric; write one main demo flow; assign owners for demo, product, and pitch; one integrator freezes scope at an agreed time and after that fixes only demo-blocking issues. | Someone who did not build the demo runs the flow end to end and marks which rubric items it satisfies. Have a fallback if the live demo fails. |
| Academic group assignment | Turn the rubric into a checklist; every section has a named author and cross-reviewer; merge a draft before the internal deadline so argument, method, and citations read as one work. Check the lecturer's rules before using agents; authors verify original sources and can explain their contribution. | The merged text answers the rubric, key claims trace to sources, and every member can explain their section. |
| Family business | Write who may decide what (prices, spending, promises to customers); run one small experiment with a cost cap, a success measure, and a decision date; use a weekly one-pager: actual numbers, problem, decisions needed, who acts. Agents help tidy data or compare options, not approve transactions. | Transaction or customer-response data supports the next decision: continue, change, or stop. For a preorder test, use paid orders and actual margin, not interest. |

## Running a grilling interview

`grilling` has two modes. The short pass is the default: it states the
inferred goal, its current focus, and any material assumption; answers what it
safely can; parks side topics; and asks independent decision-changing questions
together, each separately answerable. Round mode runs when the user asks to be
grilled or stress-tested, or when choices are costly to undo or
interdependent: it maps the design tree, asks the
whole frontier as numbered questions in one round (each with its options and a
recommendation on its own line, worded so a plain "yes" accepts it), waits for
answers, recomputes, and repeats. A
clear, reversible change needs no interview. A helper's answer returns to the
open decision and is not approval. A confirmed decision goes to
`writing-plans` only when a plan is requested.

## Shipping a change

`ship` is manual (`/skill:ship` in Pi). It reads the latest in-scope artifact
and resumes at its first unfinished step without asking you to pick a skill. It
stops and hands back when:

- the next step would change scope, acceptance, or write paths;
- required evidence cannot be obtained or a material finding persists after one
  in-scope correction;
- a decision or new permission is needed (delegation, model route, push,
  activation, deploy, secret edits);
- the work reaches its final checkpoint.

`retro` stays manual; `ship` names it and stops. Full routing table is in
[reference.md](reference.md).

## No Plan mode in Pi

Pi runs in Normal mode. Use `grilling` for decisions and `writing-plans` for
the plan. OpenCode keeps its own Plan agent when a read-only boundary is
wanted; the workflow does not depend on it.

## Adding a skill

Add `skills/<group>/<slug>/SKILL.md`. Frontmatter needs `name` and
`description`; add `disable-model-invocation: true` for manual-only skills. The
slug must match its directory. Run `python3 scripts/check-skills.py`.

When a host configures `programs.agents-fn.live` to a local checkout, edits to
existing skills apply immediately with no rebuild; only adding or removing a
skill directory needs a rebuild to update the flattened `~/.agents/skills/`
symlink list.

## Nix modules, mutable configs, and `xmsg` federation

Hosts consume `agents.fn` through `hjemModules.default`, `nixosModules.default`,
`darwinModules.default`, or `packages.<system>.suite`:

- **Mutable Claude and Codex configs:** With `syncMutableConfigs.enable = true`
  (the default), `~/.claude.json`, `~/.claude/settings.json`, and
  `~/.codex/config.toml` remain writable regular files. Activation runs
  `scripts/sync-agent-harnesses.py` to merge managed MCP servers, `rex`/`xmsg`
  hooks, `mcp__xmsg__*` permissions, and Codex hook trust hashes without
  overwriting local user preferences (`statusLine`, `theme`, `model`, plugins,
  or custom hooks). Set `syncMutableConfigs.enable = false` to fall back to a
  read-only declarative symlink for `~/.claude/settings.json`.
- **Cross-host `xmsg` federation:** Local Unix sockets are the default. See
  the next section to connect hosts.

### Pair hosts for `xmsg` federation

On every host, set:

```nix
programs.agents-fn.tools.xmsg.federation = {
  enable = true;
  tailscale.enable = true;
};
```

The service then binds `<tailscale-ip>:7788` over mutual TLS once the keys,
at least one peer, and a `100.64.0.0/10` address exist. Until then it serves
local sessions only. On NixOS it restarts by itself when those files change,
and a timer retries every minute while Tailscale is down. On macOS, restart the
LaunchAgent yourself. Open TCP 7788 on the Tailscale interface only.

1. On each host, create its key and print its pin:

   ```sh
   xmsg-federation init --node laptop
   ```

   The output ends with the `xmsg-federation peer ...` command for that host.
2. Run that command on every other host. It accepts Tailscale addresses only
   and checks the result with `xmsg check-peers` before replacing `peers.json`.
3. Confirm with `xmsg-federation status` and `xmsg list --node <peer>`.

`status` also prints why a host is still local-only. To rotate a key, run
`init --force` and register the new pin on every peer; `remove-peer` drops one.
Keys and `peers.json` live in `~/.config/xmsg/`; keep them out of Git and the
Nix store. For a fixed address without Tailscale, set
`listen = "<ip>:7788"` instead of `tailscale.enable`.

## Rex and xmsg together

Rex owns terminals, panes, and remote hosts; `xmsg` lets live Claude, Codex,
and Antigravity sessions exchange messages without manual copy-paste. Together
they cover four solo laptop-plus-VPS patterns:

- **Cross-model review:** Open a second harness beside your builder with
  `rex split -b "$REX_BLOCK" --split=right -- codex` (or `agy`). Find its
  address with `xmsg list`, send the branch and review brief with
  `xmsg send <address> "Review branch X against main"`, and read the reply with
  `xmsg replies <message-id> --wait 60` (or via the harness's `xmsg` MCP tools).
- **Use the subscription with quota left:** When one provider hits a limit,
  check live sessions with `xmsg list --status live` (or tag sessions with
  `xmsg tag add <tag>` and filter with `xmsg list --tag <tag>`). If none is
  open, launch another harness in a background tab with
  `rex run -c "$PWD" --focus=false -- claude` (or `codex` / `agy`), then route
  the next slice with `xmsg send <address> "<task>"`.
- **Run a long job on the VPS:** Register it once with
  `rex hosts add vps ssh://<host>` and check it with `rex hosts check`. Start a
  remote session with `rex -S vps new work --json`, save its `.session_id` as `$S`, and launch the job
  with `rex -S vps run -s "$S" --label tests --keep-open --focus=false -- sh -c 'cd "$HOME/repo" && exec just test'`.
  `run` prints the pane's `.block_ids[0]`; save it as `$B`. Watch or inspect it after reconnecting with `rex -S vps wait "$B" --for 10m`
  and `rex -S vps capture -s "$S" -b "$B" --trim`. With `xmsg` federation
  enabled, list remote agents with `xmsg list --node vps` and message them via
  `xmsg send <id>@vps "<task>"`.
- **Hand off a session with spent context:** Save state, checks, and the next
  step to `.local/handoff/<slug>.md` (`handoff-write`), open a fresh harness
  pane with `rex split -b "$REX_BLOCK" --split=right -c "$PWD" -- claude` (or
  `codex` / `agy`), and pass the brief path with
  `xmsg send <address> "Read .local/handoff/<slug>.md with handoff-read and continue."`.
