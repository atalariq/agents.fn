// Reusable prompt text that is inserted into the editor with /snippet.
//
// Snippets are plain Markdown files in the Pi agent directory's snippets/. The command lists
// them when called without an argument, so a new file needs no registration.
//
// Environment:
//   AGENTS_SNIPPETS_DIR   override the snippet directory

import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { readdir, readFile } from "node:fs/promises";
import { homedir } from "node:os";
import { join } from "node:path";

const directory =
  process.env.AGENTS_SNIPPETS_DIR ??
  join(process.env.PI_CODING_AGENT_DIR ?? join(homedir(), ".pi/agent"), "snippets");

export default function (pi: ExtensionAPI) {
  pi.registerCommand("snippet", {
    description: "Insert a prompt snippet into the editor",
    handler: async (args, ctx) => {
      if (ctx.mode !== "tui" || !ctx.hasUI) return;

      const files = (await readdir(directory).catch(() => []))
        .filter((file) => file.endsWith(".md"))
        .sort();
      if (files.length === 0) {
        ctx.ui.notify(`No snippets in ${directory}`, "warning");
        return;
      }

      const requested = args.trim().replace(/\.md$/, "");
      const names = files.map((file) => file.replace(/\.md$/, ""));
      const name = requested || (await ctx.ui.select("Snippet", names));
      if (!name) return;

      const text = await readFile(join(directory, `${name}.md`), "utf8").catch(() => undefined);
      if (text === undefined) {
        ctx.ui.notify(`No snippet named ${name}`, "warning");
        return;
      }
      ctx.ui.setEditorText(text.trimEnd());
    },
  });
}
