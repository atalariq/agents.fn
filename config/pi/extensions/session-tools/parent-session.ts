/**
 * parent-session.ts — Navigates the current Pi subagent session layout.
 *
 * Current pi-subagents stores a child at
 * `<sessions>/<cwd>/<parent-name>/<run-id>/run-N/session.jsonl`, and records
 * the parent session file in the child header's `parentSession` field.
 * The older `<parent-name>/tasks/<child>.jsonl` layout is still understood.
 */

import { existsSync, readdirSync, statSync } from "node:fs";
import { basename, dirname, isAbsolute, join } from "node:path";
import { readSessionHeader } from "./session-file.ts";

/**
 * Derive the parent session file path from a subagent's session file.
 * Prefers the child session header's recorded `parentSession`; falls back to
 * the current run-directory layout, then the older tasks/ layout.
 */
export function deriveParentSessionFile(
  sessionFile: string | undefined,
  fallbackParent?: string,
): string | undefined {
  if (!sessionFile) return undefined;
  const header = readSessionHeader(sessionFile);
  const fromHeader = typeof header?.parentSession === "string" ? header.parentSession : undefined;
  if (fromHeader && isAbsolute(fromHeader)) return fromHeader;

  const parentDir = dirname(sessionFile);
  if (basename(parentDir) === "tasks") {
    const parentBase = dirname(parentDir);
    return `${parentBase}.jsonl`;
  }
  if (basename(sessionFile) === "session.jsonl" && /^run-\d+$/.test(basename(parentDir))) {
    const runDir = dirname(parentDir);
    const parentBase = dirname(runDir);
    return `${dirname(parentBase)}/${basename(parentBase)}.jsonl`;
  }
  if (fallbackParent && isAbsolute(fallbackParent)) return fallbackParent;
  return undefined;
}

/**
 * Directory that holds a session's subagent transcripts.
 * Current layout nests run folders beneath the parent session's basename
 * directory; older layouts used `tasks/` below that directory.
 */
export function deriveSubagentSessionsDir(sessionFile: string): string {
  return join(dirname(sessionFile), basename(sessionFile, ".jsonl"));
}

function statSafe(path: string) {
  try {
    return statSync(path);
  } catch {
    return undefined;
  }
}

/** Regular `.jsonl` files beneath a session's subagent directory, newest first. */
export function listSubagentSessionFiles(directory: string, maxDepth = 5): string[] {
  if (!existsSync(directory)) return [];
  const found: string[] = [];
  const walk = (dir: string, depth: number): void => {
    if (depth > maxDepth) return;
    let entries: import("node:fs").Dirent[];
    try {
      entries = readdirSync(dir, { withFileTypes: true });
    } catch {
      return;
    }
    for (const entry of entries) {
      const path = join(dir, entry.name);
      if (entry.isFile() && entry.name.endsWith(".jsonl")) {
        const stat = statSafe(path);
        if (stat?.isFile()) found.push(path);
      } else if (entry.isDirectory() && !entry.isSymbolicLink()) {
        walk(path, depth + 1);
      }
    }
  };
  walk(directory, 0);
  return found.sort((left, right) => {
    const diff = (statSafe(right)?.mtimeMs ?? 0) - (statSafe(left)?.mtimeMs ?? 0);
    return diff !== 0 ? diff : left.localeCompare(right);
  });
}
