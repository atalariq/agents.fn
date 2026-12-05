---
name: hermes
installed: hermes
role: scheduled-and-persistent
---

```yaml
invocation: hermes -z "<prompt>" --in <directory>
interactive: hermes chat
gateway: hermes gateway run
reclaim_worktrees: hermes worktree
```

**Capability.** Work that must outlive a session and arrive on a schedule: queue
triage, nightly batches, webhook intake, notifications. It is the only worker
here with a long-running daemon, which is why it is the front door and the
scheduler.

**Limits.**

- `-z` is the one-shot flag; confirm its behaviour with a trivial prompt before
  relying on it for an unattended batch. The interactive path is `hermes chat`.
- State is per install: `HERMES_HOME` on one host is invisible to another. Memory
  does not transfer. The cross-host bus is the tracker and git.
- The gateway is a long-running process, so its blast radius is larger than a
  one-shot worker. Keep it on a host where a repo checkout is disposable, and
  give it a CPU and memory ceiling.

**When not to use it.** Interactive coding, or anything where a persistent daemon
holding write access is more risk than the scheduling is worth.

**Verify.** Same rule as every worker: the caller runs `verify` and reads the
diff. A daemon that says it succeeded is not evidence.
