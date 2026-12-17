# History rewrite checks

1. Before rewriting, confirm the branch and range still match the maintainer's
   approval. Use a clean worktree, coordinate with any other writer, and save
   the original head in a local recovery ref. Record the original tree ID
   (`git rev-parse 'HEAD^{tree}'`).
2. After rewriting, compare the new tip's tree ID with the saved ID; they must
   match exactly. Inspect `git log --stat`, confirm the intended base and
   commit boundaries, and rerun relevant checks.
3. If any check fails, stop and report the discrepancy and recovery ref.
   Report the tree comparison and check results even when they pass.
