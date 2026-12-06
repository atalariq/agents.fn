// Literal `$HOME/` completion for the Pi prompt.
//
// The native provider already handles `~`, absolute paths, and `@~/...`; this
// extension only adds the one token it does not expand. When the token does not
// match, the native provider answers unchanged.
//
// Environment:
//   PI_HOME_COMPLETION=0   disable the provider

import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { homeSuggestions } from "./lib/home-path.ts";

const enabled = process.env.PI_HOME_COMPLETION !== "0";

export default function (pi: ExtensionAPI) {
  if (!enabled) return;

  pi.on("session_start", (_event, ctx) => {
    if (ctx.mode !== "tui" || !ctx.hasUI) return;

    ctx.ui.addAutocompleteProvider((current) => ({
      async getSuggestions(lines, line, col, options) {
        const text = (lines[line] ?? "").slice(0, col);
        const suggestion = homeSuggestions(text);
        if (suggestion) return suggestion;
        return current.getSuggestions(lines, line, col, options);
      },
      applyCompletion(lines, line, col, item, prefix) {
        return current.applyCompletion(lines, line, col, item, prefix);
      },
      shouldTriggerFileCompletion(lines, line, col) {
        return current.shouldTriggerFileCompletion?.(lines, line, col) ?? true;
      },
    }));
  });
}
