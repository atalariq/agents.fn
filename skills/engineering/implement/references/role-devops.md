# Role: devops

The path from commit to artifact to deploy. Service code, threat modelling and
SLOs live in their own role files.

## Reproducible pipelines

- Build from an exact commit and a checked-in pipeline definition, so rerunning a
  release cannot pick up a later branch head.
- Pin actions, toolchains and runner images to immutable versions. A moving tag
  is a build that changes without a commit.
- Declare build inputs and normalise timestamps, locale and ordering where they
  affect output, so the runner that happened to be free cannot change the
  artifact.
- Make version bumps explicit and reviewable, so an upstream release cannot reach
  production without a change in source control.

## Cache correctness

- Key a cache on every input that affects the result: lockfiles, toolchain,
  platform, build flags. A stale hit that passes as fresh is worse than a miss.
- Treat a restored entry as untrusted input. Verify it, or rebuild on a mismatch.
- Broad fallback keys are fine for inputs you revalidate, never for compiled
  output.
- Do not let an untrusted job populate a cache a release job reads.

## Credentials

- Give each job short-lived credentials scoped to its step and target. Publish and
  deploy credentials do not belong in a job that only builds or tests.
- Pass build credentials through the CI secret store, not build arguments or
  copied files, so they do not survive in logs, caches, image layers or metadata.
- Inject runtime secrets at deploy or startup, never into the artifact, so
  promotion does not carry one environment's credentials into another.

## Artifact identity

- Build once and promote the same digest through every environment. Production
  then runs the bytes that passed the earlier checks.
- Record provenance binding the digest to the source commit, the pipeline run and
  the builder. Verify that binding before deploy; a label can claim anything.
- Publish immutably and deploy by digest, not by a mutable tag.
- Retain the artifact and its provenance for every supported rollback target.
  Undo must not depend on rebuilding old source with today's inputs.

## Deploy and undo

- One versioned deploy entry point across environments. A manual command that
  skips validation is a second release procedure wearing a hat.
- One undo procedure: redeploy the last known-good digest with compatible
  configuration, through the same entry point.
- Check state compatibility before switching versions, so an artifact rollback is
  not mistaken for a rollback of data it cannot read.

## Environment parity

- Keep the artifact, the deployment mechanism and the configuration schema the
  same everywhere, so the pre-production pass exercises the production path.
- Declared differences are credentials, endpoints, capacity and data. Validate
  them against the same schema, so a difference does not hide drift.
- Version non-secret configuration and record the revision used per release.

## Loud failures

- Validate target, permissions, artifact identity and required configuration
  before touching live state.
- Serialise changes to each target and stop advancement on any failed gate, so a
  partial rollout cannot report success.
- Report success only when the intended revision is active on all intended
  targets and the rollout checks pass. A deploy command returning zero is not
  that.
- On failure, exit non-zero and name the failed step, the target, and what is
  currently active.

## Checks

- Compare a clean build and a warm build of the same pinned inputs. Identical
  inputs must yield the same digest, and changing a cache input must force a miss.
- Promotion keeps the digest and rejects missing or mismatched provenance. A
  dummy credential must not appear in logs, caches or artifact layers.
- Force a rollout gate to fail in a disposable target: expect a non-zero result,
  no further promotion, and an accurate report of what is active.
- Rehearse undo in that target: the prior digest becomes active and passes the
  same checks as a forward deploy.
