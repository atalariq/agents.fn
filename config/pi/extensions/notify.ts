// Desktop notification when a Pi run settles, a dialog blocks, or a background
// subagent finishes.
//
// Policy only: `lib/terminal.ts` owns the OSC/notify-send plumbing, `title.ts`
// owns the tab title. This file decides *when* a notification is worth sending.
//
// Rules:
//   - only after `agent_settled`, so retries and queued follow-ups do not fire
//   - only for runs at least PI_NOTIFY_MIN_MS long (default 8 s)
//   - never for aborted runs
//   - a blocking decision notifies (select/confirm/input/editor), throttled to
//     one per 3 s; overlays such as /agents or FleetView (kind "custom") do not
//   - top-level subagents notify when they finish, if they ran at least
//     PI_NOTIFY_SUBAGENT_MIN_MS (default 5 s); nested and workflow agents do not,
//     because their parent reports them
//   - both subagent package event families are accepted, so switching between
//     them keeps notifications working
//   - kitty gets OSC 99 with o=unfocused, so a focused window is not interrupted
//
// Environment:
//   PI_NOTIFY=0                disable notifications
//   PI_NOTIFY_MIN_MS           minimum run duration (default 8000, 0 = always)
//   PI_NOTIFY_SUBAGENT_MIN_MS  minimum subagent duration (default 5000)
//   PI_NOTIFY_SUBAGENTS=0      disable subagent notifications
//   PI_NOTIFY_TRANSPORT        force kitty|osc9|osc777|notify-send|bel
//   PI_NOTIFY_DEBUG=<path>     append one JSON line per decision

import {
  debug,
  formatDuration,
  isTui,
  repoName,
  sendNotification,
  taskFromPrompt,
} from "./lib/terminal.ts";
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

const enabled = process.env.PI_NOTIFY !== "0";
const configuredMinMs = Number(process.env.PI_NOTIFY_MIN_MS);
const minRunMs = Number.isFinite(configuredMinMs) ? configuredMinMs : 8000;
const configuredSubagentMinMs = Number(process.env.PI_NOTIFY_SUBAGENT_MIN_MS);
const subagentMinMs = Number.isFinite(configuredSubagentMinMs) ? configuredSubagentMinMs : 5000;
const notifySubagents = process.env.PI_NOTIFY_SUBAGENTS !== "0";
const PROMPT_THROTTLE_MS = 3000;
const BLOCKING_KINDS = new Set(["select", "confirm", "input", "editor"]);

type SubagentEvent = {
  type?: string;
  description?: string;
  durationMs?: number;
  error?: string;
  parentAgentId?: string;
  workflowId?: string;
};

export default function (pi: ExtensionAPI) {
  if (!enabled) return;

  let startedAt: number | null = null;
  let task: string | undefined;
  let lastPromptNotifyAt = 0;
  let tui = false;
  let repo = "";

  pi.on("before_agent_start", async (event) => {
    if (event.messageType === "user") {
      const next = taskFromPrompt(event.prompt);
      if (next) task = next;
    }
    startedAt = Date.now();
  });

  pi.on("agent_start", async () => {
    if (startedAt === null) startedAt = Date.now();
  });

  pi.on("ui_prompt_start", async (event, ctx) => {
    if (!BLOCKING_KINDS.has(event.kind) || !isTui(ctx)) return;
    const now = Date.now();
    if (now - lastPromptNotifyAt < PROMPT_THROTTLE_MS) return;
    lastPromptNotifyAt = now;
    sendNotification("Pi menunggu persetujuan", `${event.title || event.kind} · ${repoName(ctx)}`);
  });

  pi.on("agent_settled", async (event, ctx) => {
    const started = startedAt;
    startedAt = null;
    if (event.aborted || started === null || !isTui(ctx)) return;

    const elapsed = Date.now() - started;
    if (elapsed < minRunMs) {
      debug("notify", { skipped: "short-run", elapsed });
      return;
    }
    const label = pi.getSessionName() || task;
    const body = label ? `${label} · ${formatDuration(elapsed)}` : `selesai · ${formatDuration(elapsed)}`;
    sendNotification(`${repoName(ctx)} selesai`, body);
  });

  pi.on("session_start", async (_event, ctx) => {
    tui = isTui(ctx);
    repo = repoName(ctx);
    startedAt = null;
    task = undefined;
    lastPromptNotifyAt = 0;
  });

  pi.on("session_shutdown", async () => {
    startedAt = null;
    task = undefined;
  });

  if (notifySubagents) {
    const report = (kind: "completed" | "failed") => (raw: unknown) => {
      const event = raw as SubagentEvent;
      // Nested and workflow agents report through their parent; notifying here
      // would double-count and make a busy orchestrator noisy.
      if (event.parentAgentId || event.workflowId) return;
      if (!tui || (event.durationMs ?? 0) < subagentMinMs) return;
      const label = event.type ?? "subagent";
      const detail = event.description ? ` · ${event.description}` : "";
      const spent = formatDuration(event.durationMs ?? 0);
      if (kind === "completed") {
        sendNotification(`${repo || "Pi"} · ${label}`, `selesai${detail} · ${spent}`);
      } else {
        sendNotification(
          `${repo || "Pi"} · ${label} gagal`,
          `${event.error ?? "berhenti"}${detail} · ${spent}`,
        );
      }
    };
    const asyncReport = (raw: unknown) => {
      const event = raw as { agent?: string; state?: string; success?: boolean; parentWorkflowRunId?: string };
      if (event.parentWorkflowRunId) return;
      if (!tui) return;
      const label = event.agent ?? "subagent";
      if (event.state === "complete") sendNotification(`${repo || "Pi"} · ${label}`, "selesai");
      else if (event.state === "failed") sendNotification(`${repo || "Pi"} · ${label} gagal`, "berhenti");
    };
    pi.events.on("subagents:completed", report("completed"));
    pi.events.on("subagents:failed", report("failed"));
    pi.events.on("subagent:async-complete", asyncReport);
  }
}
