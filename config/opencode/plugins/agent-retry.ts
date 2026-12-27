import { spawn } from "node:child_process";

// OpenCode 2.x runs a service for many sessions. Only watch roots prompted
// during this plugin lifetime, and cancel on new work or plugin disposal.
async function setup(ctx: any) {
  const active = new Set<string>();
  const waiting = new Map<string, ReturnType<typeof spawn>>();
  const abort = new AbortController();

  function cancel(id: string) {
    waiting.get(id)?.kill();
    waiting.delete(id);
  }

  const hook = await ctx.session.hook("prompt", async ({ sessionID }: { sessionID: string }) => {
    cancel(sessionID);
    const session = await ctx.session.get({ sessionID }).catch(() => undefined);
    if (session && !session.parentID) active.add(sessionID);
  });

  function wait(sessionID: string) {
    const child = spawn("agent-retry", ["wait", "opencode", sessionID], {
      stdio: ["ignore", "pipe", "ignore"],
    });
    waiting.set(sessionID, child);
    let prompt = "";
    child.stdout.setEncoding("utf8").on("data", chunk => { prompt += chunk; });
    child.on("error", () => {
      if (waiting.get(sessionID) === child) waiting.delete(sessionID);
    });
    child.on("close", async code => {
      if (waiting.get(sessionID) !== child) return;
      if (code !== 0 || !prompt.trim()) {
        waiting.delete(sessionID);
        return;
      }
      const session = await ctx.session.get({ sessionID }).catch(() => undefined);
      if (!session || abort.signal.aborted || waiting.get(sessionID) !== child) return;
      waiting.delete(sessionID);
      await ctx.session.prompt({ sessionID, text: prompt.trim() }).catch(() => {
        console.warn("[agent-retry] OpenCode could not resume the session");
      });
    });
  }

  const events = (async () => {
    for await (const event of ctx.event.subscribe({ signal: abort.signal })) {
      const id = event.data?.sessionID;
      if (!id) continue;
      if (event.type === "session.execution.started") cancel(id);
      if (event.type === "session.deleted" || event.type === "session.archived") {
        active.delete(id);
        cancel(id);
      }
      if (event.type === "session.execution.failed" && active.delete(id)) wait(id);
    }
  })().catch(() => {
    if (!abort.signal.aborted) console.warn("[agent-retry] OpenCode event stream interrupted");
  });

  return async () => {
    abort.abort();
    for (const id of waiting.keys()) cancel(id);
    await hook.dispose();
    await events;
  };
}

export default { id: "agent-retry", setup };
