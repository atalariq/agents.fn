import { execFile } from "node:child_process"

// Tirith guard for OpenCode shell tools.
//
// OpenCode v0.5.0 upstream setup is MCP-only, so it cannot stop a native bash
// call. This plugin runs `tirith check` before the tool executes and throws on
// a block. A checker failure (missing binary, timeout, unreadable JSON) passes
// the command through and logs, matching the core policy's fail-open default;
// warnings pass with their findings on stderr, matching the Pi adapter.
//
// Override the binary with TIRITH_BIN when testing a non-PATH install.

type Finding = {
  rule_id?: string
  severity?: string
  title?: string
  remediation?: string
}

type Verdict = {
  action?: string
  findings?: Finding[]
}

const SHELL_TOOLS = new Set(["bash", "shell"])
const TIMEOUT_MS = 10_000

function binary(): string {
  return process.env.TIRITH_BIN ?? "tirith"
}

function check(command: string): Promise<Verdict | null> {
  return new Promise((resolve) => {
    const child = execFile(
      binary(),
      ["check", "--non-interactive", "--format", "json", "--json-schema", "4"],
      { encoding: "utf8", timeout: TIMEOUT_MS, windowsHide: true },
      (error, stdout) => {
        // Exit 1 (block), 2 (warn) and 4 (deferred) still carry a JSON verdict.
        if (error && typeof (error as { code?: unknown }).code !== "number") {
          console.warn(`[tirith] check unavailable: ${(error as Error).message}`)
          return resolve(null)
        }
        try {
          resolve(JSON.parse(String(stdout ?? "").trim() || "{}") as Verdict)
        } catch {
          console.warn("[tirith] check returned non-JSON output; command passes through")
          resolve(null)
        }
      },
    )
    child.stdin?.end(command)
  })
}

function describe(findings: Finding[]): string {
  return findings
    .map((finding) => {
      const title = finding.title ?? finding.rule_id ?? "unspecified finding"
      return finding.remediation ? `- ${title}: ${finding.remediation}` : `- ${title}`
    })
    .join("\n")
}

async function guard(command: unknown): Promise<void> {
  if (process.env.TIRITH_DISABLED === "1") return
  if (typeof command !== "string" || !command.trim()) return

  const verdict = await check(command)
  if (!verdict || verdict.action === "allow") return

  const findings = Array.isArray(verdict.findings) ? verdict.findings : []

  if (verdict.action === "block") {
    throw new Error(
      `tirith blocked this command:\n${describe(findings)}\n` +
        "Run it yourself in a terminal after review if it is intentional.",
    )
  }

  if (verdict.action === "warn") {
    console.warn(`[tirith] warning:\n${describe(findings)}`)
  }
}

function shellCommand(tool: unknown, container: any): unknown {
  if (!container || typeof container !== "object") return undefined
  if (!SHELL_TOOLS.has(String(tool ?? "").toLowerCase())) return undefined
  return container.command
}

const plugin = {
  id: "tirith",

  // OpenCode 2.x: the event carries `{ tool, input }`.
  async setup(ctx: any) {
    await ctx?.tool?.hook?.("execute.before", (event: any) =>
      guard(shellCommand(event?.tool, event?.input)),
    )
  },

  // OpenCode 1.x: `tool.execute.before(input, output)`.
  async server() {
    return {
      "tool.execute.before": (input: any, output: any) =>
        guard(shellCommand(input?.tool, output?.args)),
    }
  },
}

export default plugin
export { plugin }
