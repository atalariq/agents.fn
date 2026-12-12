// Dynamic terminal title for the lab profile.
//
// Mirrors what Claude Code and Codex put in the tab bar: a spinner while the
// agent works, a distinct glyph while a dialog waits, and a check when the run
// settles. One file, one concern; notification policy lives in `notify.ts`.
//
// States:
//   idle     π - <repo>
//   working  <braille spinner> π - <task> - <repo>
//   waiting  o π - <task> - <repo>
//   done     <check> π - <task> - <repo>
//
// Environment:
//   PI_TITLE=0            disable the title
//   PI_TITLE_SPINNER_MS   frame interval, default 120
//
// Only the TUI is touched. Print, JSON, and RPC modes have no terminal to paint.

import {
  SPINNER,
  SPINNER_MS,
  TITLE_MAX,
  isTui,
  repoName,
  setTitle,
  taskFromPrompt,
  tidy,
} from "./lib/terminal.ts";
import type { ExtensionAPI, ExtensionContext } from "@earendil-works/pi-coding-agent";

const enabled = process.env.PI_TITLE !== "0";
const configuredInterval = Number(process.env.PI_TITLE_SPINNER_MS);
const intervalMs = Number.isFinite(configuredInterval) && configuredInterval >= 40 ? configuredInterval : SPINNER_MS;

function baseTitle(pi: ExtensionAPI, ctx: ExtensionContext, task?: string): string {
  const parts = [pi.getSessionName() || task, repoName(ctx)].filter(
    (part): part is string => Boolean(part),
  );
  return tidy(`π - ${parts.join(" - ")}`, TITLE_MAX);
}

export default function (pi: ExtensionAPI) {
  if (!enabled) return;

  let spinner: ReturnType<typeof setInterval> | null = null;
  let frame = 0;
  let task: string | undefined;
  let waiting = false;

  const clearSpinner = () => {
    if (spinner) clearInterval(spinner);
    spinner = null;
    frame = 0;
  };

  const glyphFor = (status: "idle" | "working" | "waiting" | "done"): string => {
    if (status === "working") return `${SPINNER[frame % SPINNER.length]} `;
    if (status === "waiting") return "o ";
    if (status === "done") return "\uf00c ";
    return "";
  };

  const paint = (ctx: ExtensionContext, status: "idle" | "working" | "waiting" | "done") => {
    if (!isTui(ctx)) return;
    setTitle(`${glyphFor(status)}${baseTitle(pi, ctx, task)}`);
  };

  const startSpinner = (ctx: ExtensionContext) => {
    clearSpinner();
    if (!isTui(ctx)) return;
    paint(ctx, "working");
    spinner = setInterval(() => {
      frame += 1;
      paint(ctx, waiting ? "waiting" : "working");
    }, intervalMs);
  };

  pi.on("before_agent_start", async (event, ctx) => {
    if (event.messageType === "user") {
      const next = taskFromPrompt(event.prompt);
      if (next) task = next;
    }
    waiting = false;
    startSpinner(ctx);
  });

  pi.on("agent_start", async (_event, ctx) => {
    if (!spinner) startSpinner(ctx);
  });

  pi.on("ui_prompt_start", async (_event, ctx) => {
    waiting = true;
    paint(ctx, "waiting");
  });

  pi.on("ui_prompt_end", async (_event, ctx) => {
    waiting = false;
    paint(ctx, spinner ? "working" : "idle");
  });

  pi.on("agent_settled", async (event, ctx) => {
    clearSpinner();
    waiting = false;
    if (event.aborted) setTitle(baseTitle(pi, ctx, task));
    else paint(ctx, "done");
  });

  pi.on("session_info_changed", async (_event, ctx) => {
    if (!spinner) paint(ctx, "idle");
  });

  pi.on("session_start", async (_event, ctx) => {
    task = undefined;
    waiting = false;
    paint(ctx, "idle");
  });

  pi.on("session_shutdown", async () => {
    clearSpinner();
    task = undefined;
    waiting = false;
  });
}
