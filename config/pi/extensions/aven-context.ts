// Aven context — injects live aven workspace state at session start.
//
// Adapted from gtheys/pi-my-rifle-ext packages/pi-aven-context (MIT): runs
// `aven prime` from the session cwd and injects the live tail of its output
// (from "## Local Conventions" onward) as a hidden custom message. Child
// sessions and branches that already carry an aven-context entry are skipped;
// a missing, slow, or failing aven never blocks startup.

import { execFile } from "node:child_process";
import { promisify } from "node:util";
import type { ExtensionAPI, ExtensionContext } from "@earendil-works/pi-coding-agent";

const execFileAsync = promisify(execFile);

const CUSTOM_TYPE = "aven-context";
const PRIMER_MARKER = "## Local Conventions";
const AVEN_TIMEOUT_MS = 5000;

export function stripPrimer(primeOutput: string): string {
  const index = primeOutput.indexOf(PRIMER_MARKER);
  if (index === -1) return "";
  return primeOutput.slice(index).trim();
}

export function isChildSession(env: Record<string, string | undefined>): boolean {
  const value = env.PI_SUBAGENT_ID;
  return typeof value === "string" && value !== "";
}

export interface MaybeInjectAvenContextDeps {
  env: Record<string, string | undefined>;
  runPrime: () => Promise<string>;
  branchHasAvenContext: () => boolean;
  sendCustomMessage: (content: string) => void;
}

export async function maybeInjectAvenContext(deps: MaybeInjectAvenContextDeps): Promise<boolean> {
  if (isChildSession(deps.env)) return false;
  if (deps.branchHasAvenContext()) return false;

  let primeOutput: string;
  try {
    primeOutput = await deps.runPrime();
  } catch {
    return false;
  }

  const context = stripPrimer(primeOutput);
  if (!context) return false;

  const content = ["Aven workspace state (live, from `aven prime`):", "", context, "", "Use the aven CLI to inspect or update these tasks."].join("\n");
  deps.sendCustomMessage(content);
  return true;
}

export default function avenContext(pi: ExtensionAPI): void {
  pi.on("session_start", async (_event, ctx: ExtensionContext) => {
    await maybeInjectAvenContext({
      env: process.env,
      runPrime: async () => {
        const result = await execFileAsync("aven", ["prime"], {
          cwd: ctx.cwd,
          timeout: AVEN_TIMEOUT_MS,
        });
        return result.stdout;
      },
      branchHasAvenContext: () =>
        ctx.sessionManager
          .getBranch()
          .some((entry) => entry.type === "custom_message" && (entry as { customType?: string }).customType === CUSTOM_TYPE),
      sendCustomMessage: (content) => {
        pi.sendMessage(
          {
            customType: CUSTOM_TYPE,
            content,
            display: false,
          },
          { triggerTurn: false },
        );
      },
    });
  });
}
