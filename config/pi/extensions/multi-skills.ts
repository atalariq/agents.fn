import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { readFile } from "node:fs/promises";
import { dirname } from "node:path";

function loadedSkills(pi: ExtensionAPI) {
  const skills = new Map<string, { name: string; filePath: string; description?: string }>();
  for (const command of pi.getCommands()) {
    if (command.source !== "skill" || !command.name.startsWith("skill:") || !command.sourceInfo?.path) continue;
    const name = command.name.slice("skill:".length);
    if (!skills.has(name)) skills.set(name, { name, filePath: command.sourceInfo.path, description: command.description });
  }
  return skills;
}

function skillReferences(text: string) {
  const names: string[] = [];
  let fence: string | undefined;
  for (const line of text.split("\n")) {
    const delimiter = /^ {0,3}(`{3,}|~{3,})(.*)$/.exec(line);
    if (fence) {
      if (delimiter && delimiter[1][0] === fence[0] && delimiter[1].length >= fence.length && !delimiter[2].trim()) {
        fence = undefined;
      }
      continue;
    }
    if (delimiter) {
      fence = delimiter[1];
      continue;
    }
    const prose = line.replace(/(?<!`)(`+)(?!`)[^\n]*?(?<!`)\1(?!`)/g, "\0");
    for (const match of prose.matchAll(/(?:^|[\s(,;])(?:\$|\/skill:)([a-z0-9-]+)(?![\w/-])/g)) {
      names.push(match[1]);
    }
  }
  return names;
}

function xmlAttribute(value: string) {
  return value.replaceAll("&", "&amp;").replaceAll('"', "&quot;")
    .replaceAll("<", "&lt;").replaceAll(">", "&gt;");
}

export default function multiSkills(pi: ExtensionAPI) {
  const hidden = new Set<string>();

  pi.on("session_start", (_event, ctx) => {
    hidden.clear();
    if (ctx.mode !== "tui") return;
    ctx.ui.addAutocompleteProvider((current) => ({
      triggerCharacters: ["$"],
      async getSuggestions(lines, row, col, options) {
        const before = lines[row].slice(0, col);
        const prefix = /(?:^|[\s(,;])(\$[a-z0-9-]*)$/.exec(before)?.[1];
        if (prefix && !options.signal.aborted) {
          const marker = `${prefix.slice(1)}probe`;
          const probe = [...lines.slice(0, row), `${before}probe`].join("\n");
          if (skillReferences(probe).at(-1) === marker) {
            const items = [...loadedSkills(pi).values()]
              .filter(({ name }) => name.startsWith(prefix.slice(1)))
              .slice(0, 20)
              .map(({ name, description }) => ({ value: `$${name} `, label: `$${name}`, description }));
            if (items.length) return { prefix, items };
          }
        }
        return current.getSuggestions(lines, row, col, options);
      },
      applyCompletion: (lines, row, col, item, prefix) => current.applyCompletion(lines, row, col, item, prefix),
      shouldTriggerFileCompletion: (lines, row, col) => current.shouldTriggerFileCompletion?.(lines, row, col) ?? true,
    }));
  });

  pi.on("input", async (event, ctx) => {
    if (event.source === "extension" || !/\$|\/skill:/.test(event.text)) return;
    const names = new Set(skillReferences(event.text));
    if (!names.size) return;
    const skills = loadedSkills(pi);
    const loaded: { name: string; path: string; body: string }[] = [];
    for (const name of names) {
      const skill = skills.get(name);
      if (!skill) continue;
      let raw: string;
      try {
        raw = await readFile(skill.filePath, "utf8");
      } catch {
        // Do not send a prompt that silently omitted an explicitly requested skill.
        ctx.ui.notify(`Could not read skill: ${name}`, "error");
        return { action: "handled" };
      }
      const body = raw.replace(/^\uFEFF?---[ \t]*\r?\n[\s\S]*?(?<=\n)---[ \t]*(?:\r?\n|$)/, "").trim();
      loaded.push({ name, path: skill.filePath, body: `References are relative to ${dirname(skill.filePath)}.\n\n${body}` });
    }
    if (!loaded.length) return;
    // Pi renders one leading skill block per user message.
    const label = loaded.map(({ name }) => name).join(", ");
    const content = loaded.length === 1 ? loaded[0].body : loaded.map(({ name, path, body }) =>
      `## ${name}\n\nSkill file: ${path}\n${body}`).join("\n\n");
    const block = `<skill name="${xmlAttribute(label)}" location="${xmlAttribute(loaded[0].path)}">\n${content}\n</skill>`;
    return { action: "transform", text: `${block}\n\n${event.text}`, images: event.images };
  });

  pi.on("before_agent_start", (event) => {
    const options = event.systemPromptOptions;
    if (hidden.size && options.skills) {
      options.skills = options.skills.filter(({ name }) => !hidden.has(name));
    }
  });

  pi.registerCommand("skills", {
    description: "Insert a skill, or hide/show skills in this session's model prompt",
    handler: async (args, ctx) => {
      const [action, ...names] = args.trim().split(/\s+/);
      const skills = ctx.getSystemPromptOptions().skills ?? [];
      if (action === "reset" && !names.length) {
        hidden.clear();
        ctx.ui.notify("Skill visibility reset.", "info");
      } else if ((action === "hide" || action === "show") && names.length && names.every((name) => skills.some((s) => s.name === name))) {
        for (const name of names) {
          if (action === "hide") hidden.add(name);
          else hidden.delete(name);
        }
        ctx.ui.notify(`Skill visibility updated: ${names.join(", ")}.`, "info");
      } else if (!action && ctx.mode === "tui" && ctx.hasUI) {
        const labels = skills.map((s) => `${s.name}${s.disableModelInvocation || hidden.has(s.name) ? " (explicit only)" : ""}`);
        if (!labels.length) return;
        const selected = await ctx.ui.select("Insert skill", labels);
        const skill = skills[labels.indexOf(selected ?? "")];
        if (skill) {
          const draft = ctx.ui.getEditorText();
          ctx.ui.setEditorText(`${draft}${draft && !/\s$/.test(draft) ? " " : ""}$${skill.name} `);
        }
      } else {
        ctx.ui.notify("Usage: /skills [hide <name...> | show <name...> | reset]", "warning");
      }
    },
  });
}
