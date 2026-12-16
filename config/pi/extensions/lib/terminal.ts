// Shared terminal primitives for the lab profile's UI extensions.
//
// This file lives one level below `extensions/`, so Pi's auto-discovery does
// not load it as an extension: discovery only reads `extensions/*.ts` and
// `extensions/*/index.ts`. `title.ts` and `notify.ts` import it explicitly.
//
// Everything here is transport plumbing. Policy (when to paint a title, when a
// run deserves a notification) stays in the extension that owns it.

import { execFile } from "node:child_process";
import { appendFileSync } from "node:fs";
import path from "node:path";
import type { ExtensionContext } from "@earendil-works/pi-coding-agent";

export const SPINNER = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"];
export const SPINNER_MS = 120;
export const TASK_MAX = 44;
export const TITLE_MAX = 120;
export const OSC9_MAX_BYTES = 255;

export function isTui(ctx: ExtensionContext): boolean {
  return ctx.mode === "tui" && ctx.hasUI && process.stdout.isTTY === true;
}

// Strip control characters and collapse whitespace before anything reaches an
// OSC sequence: a newline or ESC inside a title can break out of the sequence.
export function tidy(text: string, max: number): string {
  const flat = text
    .replace(/[\u0000-\u001f\u007f-\u009f]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
  if (flat.length <= max) return flat;
  return `${flat.slice(0, max - 1).trimEnd()}…`;
}

export function truncateBytes(text: string, max: number): string {
  if (Buffer.byteLength(text, "utf8") <= max) return text;
  let out = "";
  let bytes = 0;
  for (const char of text) {
    const size = Buffer.byteLength(char, "utf8");
    if (bytes + size > max - 3) break;
    out += char;
    bytes += size;
  }
  return `${out}…`;
}

export function taskFromPrompt(prompt: string | undefined): string | undefined {
  if (!prompt) return undefined;
  const skillName = /<skill\b[^>]*\bname\s*=\s*["']([^"']+)["']/i.exec(prompt)?.[1];
  const withoutSkills = prompt
    .replace(/<skill\b[^>]*\/>/gi, " ")
    .replace(/<skill\b[^>]*>[\s\S]*?<\/skill>/gi, " ");
  const firstLine = withoutSkills
    .split("\n")
    .map((line) => line.trim())
    .find(Boolean);
  if (!firstLine) return skillName ? tidy(`skill ${skillName}`, TASK_MAX) : undefined;
  const cleaned = firstLine
    .replace(/!?\[([^\]]*)\]\([^)]*\)/g, "$1")
    .replace(/`+/g, "")
    .replace(/^[/]+/, "")
    .replace(/^(please|tolong|bantu|kerjakan|help me|can you)\s+/i, "");
  return tidy(cleaned, TASK_MAX) || undefined;
}

export function repoName(ctx: ExtensionContext): string {
  const cwd = ctx.sessionManager.getCwd();
  const base = path.basename(cwd);
  return base && base !== "/" ? base : cwd;
}

export function writeRaw(sequence: string): void {
  if (!process.stdout.isTTY) return;
  process.stdout.write(sequence);
}

export function setTitle(text: string): void {
  writeRaw(`\x1b]0;${tidy(text, TITLE_MAX)}\x07`);
}

export function inTmux(): boolean {
  return Boolean(process.env.TMUX) || (process.env.TERM ?? "").startsWith("tmux");
}

export function tmuxPassthrough(sequence: string): string {
  return `\x1bPtmux;${sequence.replace(/\x1b/g, "\x1b\x1b")}\x1b\\`;
}

export type Transport = "kitty" | "osc9" | "osc777" | "notify-send" | "bel";

const TRANSPORTS: Transport[] = ["kitty", "osc9", "osc777", "notify-send", "bel"];

export function detectTransport(): Transport {
  const override = process.env.PI_NOTIFY_TRANSPORT as Transport | undefined;
  if (override && TRANSPORTS.includes(override)) return override;

  const term = (process.env.TERM ?? "").toLowerCase();
  const program = (process.env.TERM_PROGRAM ?? "").toLowerCase();
  if (term.includes("kitty") || process.env.KITTY_WINDOW_ID) return "kitty";

  if (
    program === "ghostty" ||
    program === "wezterm" ||
    program === "iterm.app" ||
    program === "warpterminal" ||
    program === "warp"
  ) {
    return "osc9";
  }

  if (term.includes("foot") || term.includes("rxvt")) return "osc777";
  if (process.env.DBUS_SESSION_BUS_ADDRESS) return "notify-send";
  return "bel";
}

export function debug(scope: string, line: Record<string, unknown>): void {
  const target = process.env.PI_NOTIFY_DEBUG;
  if (!target) return;
  try {
    // Append-only, best effort. Losing a debug line must never affect the run.
    appendFileSync(target, `${JSON.stringify({ scope, ...line })}\n`);
  } catch {
    // ignore
  }
}

export function sendNotification(title: string, body: string): void {
  const transport = detectTransport();
  const message = truncateBytes(tidy(body, 200), OSC9_MAX_BYTES);
  const safeTitle = truncateBytes(tidy(title, 80), 120);
  debug("notify", { transport, title: safeTitle, body: message, tmux: inTmux() });

  if (transport === "notify-send") {
    execFile("notify-send", ["-a", "Pi", "-u", "normal", safeTitle, message], (error) => {
      if (!error) return;
      // No daemon or no binary: a bell still reaches every terminal.
      debug("notify", { fallback: "bel", error: String(error) });
      writeRaw("\x07");
    });
    return;
  }

  if (transport === "kitty") {
    // Two-part OSC 99: title first, then body. The shared id replaces the
    // previous Pi notification instead of stacking another one.
    const id = `pi-${process.pid}`;
    const titlePart = `\x1b]99;i=${id}:o=unfocused:d=0;${safeTitle}\x1b\\`;
    const bodyPart = `\x1b]99;i=${id}:o=unfocused:p=body;${message}\x1b\\`;
    writeRaw(inTmux() ? tmuxPassthrough(titlePart + bodyPart) : titlePart + bodyPart);
    return;
  }

  let sequence: string;
  if (transport === "osc9") {
    sequence = `\x1b]9;${message}\x07`;
  } else if (transport === "osc777") {
    sequence = `\x1b]777;notify;${safeTitle};${message}\x07`;
  } else {
    sequence = "\x07";
  }
  writeRaw(inTmux() ? tmuxPassthrough(sequence) : sequence);
}

export function formatDuration(ms: number): string {
  const seconds = Math.round(ms / 1000);
  if (seconds < 60) return `${seconds}s`;
  const minutes = Math.floor(seconds / 60);
  return `${minutes}m ${seconds % 60}s`;
}
