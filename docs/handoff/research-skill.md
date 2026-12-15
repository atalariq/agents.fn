# Handoff: Upgrade the research skill for repository internals

- Repository: git@github.com:atalariq/agents.fn
- Task: none
- Worktree: `.`
- Branch: `main`
- Revision: `11ce99b34f3cda3a8da7b61baa5b4038ab7db935` (ahead 5 of `origin/main`)
- Session: pi `01a2780a-ef16-7560-ab7c-0344eddc3446`; actor atalariq

## Outcome

No implementation yet. The owner asked to upgrade the existing `research`
skill so every repository/link request becomes a deep internal audit, not a
README summary. The current `skills/discover/research/SKILL.md` covers source
quality, version boundaries and findings/inference separation, but it lacks a
repository-audit protocol: clone shallow, read entrypoints/manifests/CI/tests,
compare README claims against the render path, record licence and platform
constraints, label a static audit when tests were not run, and close with a
disposition.

The owner's exact feedback in this session: “Next time kalau aku suruh research
suatu link/repo, kulik dalamnya, jangan cuma luarnya aja.” The same standard is
now recorded in the video project ledger, but it has not been ported into the
shared skill.

## Changed files

- `skills/discover/research/`: no changes; this is the target.
- `config/pi/agents/researcher.md`: unstaged; this session removed
  `mcp:context7` from `tools` so background research children can resolve their
  tool allowlist. Backup `config/pi/agents/researcher.md.bak-context7fix` is
  untracked.
- `config/pi/agents/reviewer.md`: the same removal and backup.
- `config/claude/settings.json`, `config/pi/settings.json`: pre-existing
  unstaged edits, not made by this task; leave untouched.

## Checks

- `python3 scripts/check-skills.py` from the repository root: exit 0,
  `skills ok: 36`.
- `git diff --check` from the repository root: exit 0, no output.
- Not run: `just test`, `./scripts/check-public.sh`; no skill or config change
  was applied in this handoff. Run both after the skill edit.

## Decisions and proposed scope

- Upgrade the existing `research` skill. Do not add a new skill or a catalog
  entry; `docs/reference.md` explicitly treats `research` as the “what do the
  sources say” skill.
- Add a **Repository and link audits** section to
  `skills/discover/research/SKILL.md`, covering:
  - clone the repo shallow (blobless/sparse for large trees); do not rely on
    README or search snippets;
  - inspect entrypoints, manifests, lockfiles, install scripts, CI, tests and
    licence files; trace the actual render/edit path;
  - compare README claims against imports and runtime behaviour; flag unpinned
    `npx`, cloud calls, telemetry, shell execution and API keys;
  - record licence and Linux/NixOS constraints;
  - run tests/build only when safe and read-only; otherwise label the result a
    static audit and say what was not run;
  - end with a disposition (Adopt/Trial/Reference/Watch/Reject) and the event
    that would change it.
- Keep the existing rules: primary sources first, version boundaries, no
  private queries, findings vs inference, cited claims, and a final reread of
  each material finding.
- Proposed write paths: `skills/discover/research/SKILL.md` only. Add
  `skills/discover/research/references/repo-audit.md` only if the checklist
  would make the SKILL.md too long; every internal path reference must resolve
  for `scripts/check-skills.py`.
- Acceptance: a repo/link request produces an internal audit with file-level
  evidence, licence/platform/security notes and a disposition; a request that
  cannot run tests is explicitly labelled static; the existing source-quality
  behaviour still works.

## Remaining work

- Owner approval of the exact write scope above.
- Implement the section and, if used, the reference file.
- Run the checks in this order: `python3 scripts/check-skills.py`,
  `./scripts/check-public.sh`, `just test`, `git diff --check`.
- Manually try a repo-audit prompt and a normal source-research prompt to
  confirm the skill keeps both behaviours.

## Owner-only steps

- Review this scope and approve or narrow it. No command is required. Do not
  commit, push, or change harness config under this handoff.

## Next action

Owner approves or narrows the write scope; then an implementer edits
`skills/discover/research/SKILL.md` and runs the checks above.
