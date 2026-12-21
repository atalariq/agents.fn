/**
 * session-file.ts — Read and locate Pi session files by path or by cwd.
 *
 * Pi encodes a session's launch cwd into its storage directory name
 * (`--<cwd with leading slash stripped and every "/" replaced by "-">--`)
 * under a sessions root (`~/.pi/agent/sessions/` by default).
 * This module owns that encoding plus a generic JSONL session-file reader,
 * so callers can read an arbitrary session file without hand-rolling either.
 */

import { closeSync, existsSync, fstatSync, lstatSync, openSync, readSync, readdirSync, statSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

/** Parsed JSONL entry with at least a `type` discriminant. */
export interface ParsedEntry {
  type: string;
  [key: string]: unknown;
}

/**
 * Read and parse session entries from a JSONL file.
 *
 * Filters out the session header (type: "session") and returns only
 * session entries (messages, compaction, model changes, etc.).
 * Returns undefined if the file does not exist.
 */
const MAX_SESSION_FILE_BYTES = 64 * 1024 * 1024;
const MAX_SESSION_HEADER_BYTES = 64 * 1024;

/** Read up to a byte cap from a regular file descriptor; links and non-files are rejected. */
function readRegularBounded(file: string, maxBytes: number, allowLarger = false): Buffer | undefined {
  let fd: number | undefined;
  try {
    const linkStat = lstatSync(file);
    if (!linkStat.isFile()) return undefined;
    fd = openSync(file, "r");
    const stat = fstatSync(fd);
    if (!stat.isFile() || (!allowLarger && stat.size > maxBytes)) return undefined;
    const chunks: Buffer[] = [];
    let total = 0;
    const buffer = Buffer.alloc(64 * 1024);
    for (;;) {
      const read = readSync(fd, buffer, 0, buffer.length, null);
      if (read <= 0) break;
      total += read;
      if (total > maxBytes) return undefined;
      chunks.push(Buffer.from(buffer.subarray(0, read)));
    }
    return Buffer.concat(chunks);
  } catch {
    return undefined;
  } finally {
    if (fd !== undefined) closeSync(fd);
  }
}

/** Read only the first JSONL line (the session header), bounded and regular-file only. */
export function readSessionHeader(file: string): Record<string, unknown> | undefined {
  const buffer = readRegularBounded(file, MAX_SESSION_HEADER_BYTES, true);
  if (!buffer) return undefined;
  const firstLine = buffer.toString("utf8").split("\n", 1)[0] ?? "";
  try {
    const parsed = JSON.parse(firstLine) as Record<string, unknown>;
    return parsed && typeof parsed === "object" && parsed.type === "session" ? parsed : undefined;
  } catch {
    return undefined;
  }
}

/** Read and parse session entries from a JSONL file, skipping the header. */
export function readSessionFileEntries(
  file: string,
): ParsedEntry[] | undefined {
  const buffer = readRegularBounded(file, MAX_SESSION_FILE_BYTES);
  if (!buffer) return undefined;
  const content = buffer.toString("utf8");
  const entries: ParsedEntry[] = [];
  for (const line of content.split("\n")) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    try {
      const parsed = JSON.parse(trimmed) as ParsedEntry;
      if (parsed.type === "session") continue;
      entries.push(parsed);
    } catch {
      // Skip malformed lines
    }
  }
  return entries;
}

/** Whether a session file exists on disk. */
export function sessionFileExists(file: string): boolean {
  try {
    return lstatSync(file).isFile();
  } catch {
    return false;
  }
}

/**
 * Encode a cwd to Pi's session-directory name: strip the leading `/`,
 * replace every `/` with `-`, and wrap the result in `--…--`.
 */
export function encodeCwdToSessionDirName(cwd: string): string {
  const stripped = cwd.startsWith("/") ? cwd.slice(1) : cwd;
  return `--${stripped.replaceAll("/", "-")}--`;
}

function defaultSessionsRoot(): string {
  const agentDir = process.env.PI_CODING_AGENT_DIR?.trim();
  if (agentDir) return join(agentDir, "sessions");
  return join(homedir(), ".pi", "agent", "sessions");
}
/**
 * Derive the sessions root directory from the current session file.
 *
 * Locates `currentCwd`'s encoded segment (`/--…--/`) inside
 * `currentSessionFile` and returns the path prefix before it — this works
 * for both a normal session file and a subagent's nested `tasks/` file,
 * since the encoded segment is a path prefix in both.
 * Falls back to `~/.pi/agent/sessions` when the session file is undefined
 * or the encoded segment is not found in it.
 */
export function deriveSessionsRoot(
  currentSessionFile: string | undefined,
  _currentCwd: string,
): string {
  if (currentSessionFile) {
    const normalized = currentSessionFile.replace(/\\/g, "/");
    const marker = "/sessions/";
    const markerIndex = normalized.indexOf(marker);
    if (markerIndex !== -1) return normalized.slice(0, markerIndex + "/sessions".length);
  }
  return defaultSessionsRoot();
}

/**
 * List absolute paths of `.jsonl` files in a session directory, newest
 * first (by mtime, tie-broken by filename).
 * Returns an empty array if the directory does not exist.
 */
export function listSessionFiles(directory: string): string[] {
  if (!existsSync(directory)) return [];

  return readdirSync(directory)
    .filter((name) => name.endsWith(".jsonl"))
    .map((name) => join(directory, name))
    .filter((path) => {
      try {
        return lstatSync(path).isFile();
      } catch {
        return false;
      }
    })
    .sort((a, b) => {
      const mtimeDelta = statSync(b).mtimeMs - statSync(a).mtimeMs;
      return mtimeDelta !== 0 ? mtimeDelta : a.localeCompare(b);
    });
}
