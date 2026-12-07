# Tutorial: one small change, from a raw request to a handoff

This walks one change through the loop with the smallest number of steps. The
example is a documentation link that is wrong. Substitute your own.

## 0. Start from the repository, not from memory

```sh
cd /path/to/agents.nix
git status --short
just check          # or: python3 scripts/check-skills.py
```

If the tree is dirty with work that is not yours, stop and say so. Do not
bundle your change with it.

## 1. Name the artifact you have

The request is raw: "the README points at a page that does not exist". That is
an unclear request, not a spec. Run `triage` (`/skill:triage`): it records the
write scope, the acceptance check and a readiness decision. If it says the
request is small and clear, skip the rest of the planning.

## 2. Make the smallest change

Open the file, not a copy. Fix the link. One intent, one diff:

```sh
git diff
```

## 3. Verify against the request, not against your intent

The acceptance check from step 1 was "the link resolves in the repository". So:

```sh
test -f docs/how-to.md && echo ok
python3 scripts/check-skills.py
git diff --stat
```

A green command that does not prove the criterion is not verification. If a
check cannot run (no builder, no credentials), write that down instead of
implying it passed.

## 4. Review before release, not after

Run `review-diff` (`/skill:review-diff`) with the diff as the artifact. It
returns findings or an explicit "no findings" plus what it checked.

## 5. Hand over

Run `handoff-write` (`/skill:handoff-write`) when the session is ending, or
when the owner's next step needs a command you may not run. The handoff names:

- the files changed;
- the checks run, with their result;
- what is still open and which owner gate blocks it;
- the one next action, as an exact command.

## 6. Stop at the owner gate

Pushing, activating a host, deploying, editing a secret and unlocking a vault
belong to the owner. Prepare them, print the command, and stop:

```sh
git add README.md docs/how-to.md
git commit -m "docs: point the README at the documentation index"
# owner: git push
```

`ship` (`/skill:ship`) does this whole sequence when you invoke it, but it does
not run the manual-only skills (`deliver`, `retro`, `finish-branch`,
`card-approve`, `card-import`) for you. It names them and stops.
