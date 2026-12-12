// Host label for a session that runs over SSH.
//
// Local sessions stay quiet: the label sits after the git segment only when
// SSH_CONNECTION is set, instead of enabling the hostname segment everywhere.
// It falls back to a status row when pi-open-tui does not own the footer.
//
// Environment:
//   AGENTS_SSH_HOST_LABEL=0   disable the label

import type { ExtensionAPI, ExtensionContext } from "@earendil-works/pi-coding-agent";
import { hostname } from "node:os";

const KEY = "agents-nix:ssh-host";
const enabled = process.env.AGENTS_SSH_HOST_LABEL !== "0" && Boolean(process.env.SSH_CONNECTION);

export default function (pi: ExtensionAPI) {
  if (!enabled) return;

  const shortHost = hostname().split(".")[0] || "remote";
  let context: ExtensionContext | undefined;
  let lifecycle: string | undefined;

  const label = (current: ExtensionContext) =>
    current.ui.theme.fg("dim", "on ") + current.ui.theme.fg("accent", shortHost);

  const publish = () => {
    if (!context) return;
    const text = label(context);
    if (lifecycle === undefined) {
      context.ui.setStatus(KEY, text);
      return;
    }
    context.ui.setStatus(KEY, undefined);
    pi.events.emit("open-tui:footer:set", {
      lifecycle,
      key: KEY,
      position: { after: "git" },
      text,
    });
  };

  pi.events.on("open-tui:footer:state", (data: unknown) => {
    if (!context || data === null || typeof data !== "object") return;
    const state = data as { available?: unknown; lifecycle?: unknown };
    if (state.available === true && typeof state.lifecycle === "string" && state.lifecycle.length > 0) {
      if (lifecycle === state.lifecycle) return;
      lifecycle = state.lifecycle;
    } else if (state.available === false) {
      if (lifecycle === undefined) return;
      lifecycle = undefined;
    } else {
      return;
    }
    publish();
  });

  pi.on("session_start", (_event, nextContext) => {
    if (nextContext.mode !== "tui" || !nextContext.hasUI) return;
    context = nextContext;
    publish();
    pi.events.emit("open-tui:footer:query", undefined);
  });

  pi.on("session_shutdown", () => {
    const previousContext = context;
    const previousLifecycle = lifecycle;
    context = undefined;
    lifecycle = undefined;
    if (previousLifecycle !== undefined) {
      pi.events.emit("open-tui:footer:remove", { key: KEY, lifecycle: previousLifecycle });
    }
    previousContext?.ui.setStatus(KEY, undefined);
  });
}
