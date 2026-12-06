// `$HOME/` path completion for the Pi editor.
//
// Pi 1.8 already completes `~`, absolute paths, and `@~/...` through the native
// provider. It does not expand a literal `$HOME/`. This module fills only that
// gap and leaves every other token to the provider below it.

import { readdirSync, statSync } from "node:fs";
import { homedir } from "node:os";
import { join, resolve, sep } from "node:path";

export type CompletionItem = {
  value: string;
  label: string;
  description?: string;
};

export type CompletionSuggestion = {
  prefix: string;
  items: CompletionItem[];
};

const TOKEN = /(^|[\s"'`])((?:@)?"?\$HOME\/[^\s"'`]*)$/;
const SENSITIVE = [
  ".ssh",
  ".aws",
  ".gnupg",
  ".kube",
  ".password-store",
  ".config/gh",
];

function isSensitive(dir: string, home: string): boolean {
  const homeRoot = resolve(home);
  const target = resolve(dir);
  if (target === homeRoot) return false;
  if (!target.startsWith(homeRoot + sep)) return target.startsWith("/etc/ssh");
  const relative = target.slice(homeRoot.length + 1);
  return SENSITIVE.some((entry) => relative === entry || relative.startsWith(entry + sep));
}

function readEntries(dir: string): Array<{ name: string; dir: boolean }> {
  try {
    return readdirSync(dir, { withFileTypes: true }).map((entry) => ({
      name: entry.name,
      dir: entry.isDirectory(),
    }));
  } catch {
    return [];
  }
}

/**
 * Return a suggestion when the token before the cursor is `$HOME/...`,
 * optionally prefixed by `@` and/or a quote. Everything else returns null so the
 * caller can delegate to Pi's native provider.
 */
export function homeSuggestions(
  textBeforeCursor: string,
  home: string = homedir(),
  limit = 100,
): CompletionSuggestion | null {
  const match = TOKEN.exec(textBeforeCursor);
  if (!match) return null;

  const raw = match[2] ?? "";
  const at = raw.startsWith("@") ? "@" : "";
  const rest = raw.slice(at.length);
  const quote = rest.startsWith('"') ? '"' : "";
  const token = rest.slice(quote.length);
  if (!token.startsWith("$HOME/")) return null;

  const suffix = token.slice("$HOME/".length);
  const slash = suffix.lastIndexOf("/");
  const dirPart = slash === -1 ? "" : suffix.slice(0, slash);
  const partial = slash === -1 ? suffix : suffix.slice(slash + 1);
  const searchDir = dirPart ? join(home, dirPart) : home;

  if (isSensitive(searchDir, home)) return null;
  try {
    if (!statSync(searchDir).isDirectory()) return null;
  } catch {
    return null;
  }

  const lower = partial.toLowerCase();
  const entries = readEntries(searchDir)
    .filter((entry) => {
      if (partial.startsWith(".")) return entry.name.startsWith(partial);
      if (entry.name.startsWith(".")) return false;
      return entry.name.toLowerCase().startsWith(lower);
    })
    .sort((a, b) => Number(b.dir) - Number(a.dir) || a.name.localeCompare(b.name))
    .slice(0, limit);

  if (entries.length === 0) return null;

  const lead = at + quote;
  return {
    prefix: raw,
    items: entries.map((entry) => {
      const absolute = join(searchDir, entry.name);
      const path = entry.dir ? `${absolute}/` : absolute;
      return {
        value: `${lead}${path}`,
        label: entry.name + (entry.dir ? "/" : ""),
        description: absolute,
      };
    }),
  };
}
