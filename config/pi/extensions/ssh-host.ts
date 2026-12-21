// Host label for a session that runs over SSH.
//
// Local sessions stay quiet: the label appears only when SSH_CONNECTION is set,
// instead of enabling a hostname segment everywhere. It renders through the
// extension status row, which the Starship footer aggregates.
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

  pi.on("session_start", (_event, nextContext) => {
    if (nextContext.mode !== "tui" || !nextContext.hasUI) return;
    context = nextContext;
    const theme = nextContext.ui.theme;
    nextContext.ui.setStatus(KEY, `${theme.fg("dim", "on ")}${theme.fg("accent", shortHost)}`);
  });

  pi.on("session_shutdown", () => {
    context?.ui.setStatus(KEY, undefined);
    context = undefined;
  });
}
