#!/usr/bin/env python3
"""Single-host Pi worker control via the installed Rex and xmsg CLIs."""

import argparse
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

UUID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
MESSAGE = r"[0-9A-HJKMNP-TV-Z]{26}"
KEY = r"[A-Za-z0-9_-]{1,80}"
FLAVOR = "com.superlogical.terminal.shell"

# shortcut: Pi has no per-message completion hook in xmsg; use an isolated
# profile extension until xmsg or Pi exposes correlated lifecycle receipts.
OBSERVER = r'''
import { createHash } from "node:crypto";
import { readFileSync, writeFileSync, renameSync } from "node:fs";
import { join } from "node:path";

export default function (pi) {
  const dir = process.env.REX_BRIDGE_RECEIPTS;
  let current;
  function record(id, data) {
    const file = join(dir, id + ".json");
    writeFileSync(file + ".tmp", JSON.stringify(data), { mode: 0o600 });
    renameSync(file + ".tmp", file);
  }
  pi.on("input", (event, ctx) => {
    if (event.source !== "extension" || current) return { action: "handled" };
    const [header, body] = event.text.split("\n\n", 2);
    const id = /^\[xmsg\][^\n]*\bmessage_id=([0-9A-HJKMNP-TV-Z]{26})\b/.exec(header)?.[1];
    const payload = /^rex-bridge ([0-9a-f]{32}) ([A-Za-z0-9+/=]+)$/.exec(body ?? "");
    if (!id || !payload) return { action: "handled" };
    const [, nonce, encoded] = payload;
    try {
      const expected = readFileSync(join(dir, "request-" + nonce), "utf8");
      const digest = createHash("sha256").update(encoded).digest("hex");
      if (expected !== digest) return { action: "handled" };
      writeFileSync(join(dir, "seen-" + nonce), "", { flag: "wx", mode: 0o600 });
    } catch {
      return { action: "handled" };
    }
    current = { id, leaf: ctx.sessionManager.getLeafId() };
    return { action: "transform", text: Buffer.from(encoded, "base64").toString("utf8") };
  });
  pi.on("agent_start", () => {
    if (current) record(current.id, { state: "running" });
  });
  pi.on("agent_settled", (event, ctx) => {
    if (!current) return;
    const { id, leaf } = current;
    current = undefined;
    const branch = ctx.sessionManager.getBranch();
    const last = branch.slice(branch.findIndex((entry) => entry.id === leaf) + 1)
      .findLast((entry) => entry.type === "message" && entry.message.role === "assistant")?.message;
    if (event.aborted || last?.stopReason !== "stop") {
      record(id, { state: event.aborted ? "aborted" : "failed" });
      return;
    }
    const summary = last.content.filter((part) => part.type === "text").map((part) => part.text)
      .join("\n").split("\n").slice(0, 4).join("\n").slice(0, 1200);
    record(id, { state: "done", summary });
  });
}
'''


class BridgeError(Exception):
    pass


def checked(pattern, value, label):
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise BridgeError(f"Invalid {label}")
    return value


def command(args, *, stdin=None):
    try:
        result = subprocess.run(args, input=stdin if stdin is not None else "", text=True,
                                capture_output=True, timeout=45, check=True)
        value = json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise BridgeError(f"{args[0]} call failed; check service and target before retrying") from exc
    if not isinstance(value, dict):
        raise BridgeError(f"{args[0]} did not return a JSON object")
    return value


def process_birth(pid, block, worker):
    if type(pid) is not int or pid <= 1:
        raise BridgeError("Invalid Pi process ID")
    path = Path(f"/proc/{pid}")
    try:
        stat = (path / "stat").read_text().rsplit(")", 1)[1].split()[19]
        env = (path / "environ").read_bytes().split(b"\0")
        if {f"REX_BLOCK={block}".encode(), f"REX_BRIDGE_WORKER={worker}".encode()} <= set(env):
            return stat
    except (OSError, IndexError):
        pass
    raise BridgeError("Pi process no longer matches this worker and block")


def write_json(path, value):
    with path.open("x", encoding="utf-8") as file:
        json.dump(value, file)


def read_json(path):
    try:
        value = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        raise BridgeError("Missing or invalid bridge state") from exc
    if not isinstance(value, dict):
        raise BridgeError("Bridge state must be a JSON object")
    return value


class Bridge:
    def __init__(self, root, server, run=command):
        self.root = Path(root).resolve()
        if not server.startswith("unix:///"):
            raise BridgeError("Only a local Rex Unix socket is supported")
        self.rex = ["rex", "--autostart=false", "-S", server, "--timeout", "4s"]
        self.run = run

    def api(self, method, args=None):
        return self.run([*self.rex, "api", "call", method, "-"], stdin=json.dumps(args or {}))

    def instance(self):
        return checked(UUID, self.api("server.status").get("instance_id"), "Rex instance ID")

    def roster(self, node=None):
        flags = ["--node", node] if node else []
        response = self.run(["xmsg", "list", "--kind", "instance", "--limit", "500", "--json", *flags])
        nodes = response.get("nodes", [])
        if not nodes or nodes[0].get("status") != "ok" or nodes[0].get("detail") == "truncated":
            raise BridgeError("Cannot identify local xmsg node")
        if response.get("truncated") or (node and (len(nodes) != 1 or nodes[0].get("node") != node)):
            raise BridgeError("xmsg recipient list is ambiguous or truncated")
        return checked(r"[A-Za-z0-9_.-]+", nodes[0].get("node"), "xmsg node"), response.get("recipients", [])

    def peer(self, worker):
        node, recipients = self.roster(worker["node"])
        matches = [row for row in recipients if row.get("node") == node and row.get("harness") == "pi"
                   and row.get("label") == worker["worker_id"] and row.get("status") == "live"]
        if len(matches) != 1:
            raise BridgeError("Worker has no unique live xmsg address")
        address = checked(UUID + r"(?:~[1-9][0-9]*)?@" + re.escape(node), matches[0].get("address"), "xmsg address")
        result = self.run(["xmsg", "locate", "--json", address])
        locators = result.get("locators", [])
        if len(locators) != 1 or locators[0].get("reason") != "live" or locators[0].get("native_id") != worker["worker_id"]:
            raise BridgeError("xmsg did not attest the worker's Pi session")
        if locators[0].get("recipient", {}).get("address") != address:
            raise BridgeError("xmsg returned a different address")
        return address

    def birth(self, worker):
        session = checked(r"session:" + UUID, worker.get("session_id"), "Rex session ID")
        block = checked(r"block:" + UUID, worker.get("block_id"), "Rex block ID")
        if self.instance() != worker["instance_id"]:
            raise BridgeError("Rex server instance changed")
        record = self.run([*self.rex, "block", "call", "-s", session, "-b", block, "process"])
        child = record.get("child") or {}
        executable = child.get("path")
        if (record.get("last_exit") is not None or child.get("cwd") != worker["cwd"]
                or not isinstance(executable, str) or not Path(executable).is_absolute()
                or (worker.get("pi") is not None and executable != worker["pi"])
                or (worker.get("pi") is None and Path(executable).name != "pi")):
            raise BridgeError("Block is not running its original Pi command in the expected directory")
        pid = child.get("pid")
        if not isinstance(pid, int) or isinstance(pid, bool):
            raise BridgeError("Pi process ID is unavailable")
        return pid, process_birth(pid, block, worker["worker_id"]), executable

    def load(self, worker_id):
        checked(UUID, worker_id, "worker ID")
        path = self.root / worker_id / "worker.json"
        if not path.is_file():
            raise BridgeError("Unknown worker ID")
        worker = read_json(path)
        if worker.get("worker_id") != worker_id:
            raise BridgeError("Worker ID does not match its manifest")
        return worker

    def live(self, worker):
        if self.birth(worker) != (worker["pid"], worker["birth"], worker["pi"]):
            raise BridgeError("Pi process generation changed")

    def list(self):
        result = []
        for manifest in sorted(self.root.glob("*/worker.json")):
            row = {"worker_id": manifest.parent.name, "state": "unknown"}
            try:
                worker = self.load(manifest.parent.name)
                self.live(worker)
                if self.peer(worker) == worker["address"]:
                    row = {"worker_id": worker["worker_id"], "state": "live", "address": worker["address"],
                           "session_id": worker["session_id"], "block_id": worker["block_id"]}
            except BridgeError:
                pass
            result.append(row)
        return {"workers": result}

    def dispatch(self, cwd, profile, extension, model=None):
        if not cwd.is_dir() or not profile.is_dir() or not extension.is_file():
            raise BridgeError("Dispatch requires an existing cwd, isolated Pi profile, and xmsg extension file")
        if profile == (Path.home() / ".pi/agent").resolve():
            raise BridgeError("Use an isolated Pi profile, not the active Pi profile")
        pi = shutil.which("pi")
        if not pi:
            raise BridgeError("Pi is not on PATH")
        node, _ = self.roster()
        worker_id = str(uuid.uuid4())
        folder = self.root / worker_id
        folder.mkdir(mode=0o700)
        observer = folder / "observer.ts"
        observer.write_text(OBSERVER)
        argv = [pi, "--agent-dir", str(profile), "--session-dir", str(folder / "sessions"),
                "--session-id", worker_id, "--name", worker_id, "--no-extensions", "--no-approve",
                "--no-mcp", "--no-skills", "--no-prompt-templates", "--no-tools", "-e", str(extension), "-e", str(observer)]
        if model:
            argv.extend(["--model", model])
        instance = self.instance()
        options = {"shell": "none", "cwd": str(cwd), "command": argv, "exit": {"on_completion": True},
                   "env": {"REX_BRIDGE_WORKER": worker_id, "REX_BRIDGE_RECEIPTS": str(folder)}}
        created = self.api("session.create", {"label": f"rex-worker-{worker_id}", "idempotency_key": worker_id,
                           "initial_windows": [{"window_label": "Pi worker", "layout": {"block": {"flavor": FLAVOR, "options": options}}}]})
        session = checked(r"session:" + UUID, created.get("session_id"), "Rex session ID")
        block = checked(r"block:" + UUID, created["initial_windows"][0]["block_ids"][0], "Rex block ID")
        worker = {"worker_id": worker_id, "instance_id": instance, "session_id": session, "block_id": block,
                  "cwd": str(cwd), "node": node}
        error = None
        for _ in range(30):
            try:
                pid, birth, executable = self.birth(worker)
                address = self.peer(worker)
                ready = {**worker, "pid": pid, "birth": birth, "pi": executable, "address": address}
                write_json(folder / "worker.json", ready)
                return ready
            except BridgeError as exc:
                error = exc
                time.sleep(0.25)
        raise BridgeError(f"Worker did not become ready ({error}); inspect Rex block {block} in {session}")

    def send(self, worker_id, key, body):
        checked(KEY, key, "idempotency key")
        if not body.strip() or len(body.encode()) > 12_000:
            raise BridgeError("Prompt must contain 1–12000 UTF-8 bytes")
        worker = self.load(worker_id)
        folder = self.root / worker_id
        encoded = base64.b64encode(body.encode()).decode()
        digest = hashlib.sha256(encoded.encode()).hexdigest()
        request = folder / ("key-" + key)
        if request.exists():
            previous = read_json(request)
            if previous["digest"] != digest:
                raise BridgeError("Idempotency key was already used with a different prompt")
            nonce = checked(r"[0-9a-f]{32}", previous.get("nonce"), "request nonce")
        else:
            nonce = uuid.uuid4().hex
            (folder / ("request-" + nonce)).write_text(digest)
            write_json(request, {"nonce": nonce, "digest": digest})
        self.live(worker)
        if self.peer(worker) != worker["address"]:
            raise BridgeError("xmsg address changed; refusing to use another fork")
        result = self.run(["xmsg", "send", "--json", "--idempotency-key", f"{worker_id}:{key}", worker["address"], "-"],
                          stdin=f"rex-bridge {nonce} {encoded}")
        if result.get("address") != worker["address"]:
            raise BridgeError("xmsg response named a different target; do not resend automatically")
        return {"message_id": checked(MESSAGE, result.get("message_id"), "message ID"), "transport": result.get("outcome")}

    def summary(self, worker_id, message_id):
        checked(MESSAGE, message_id, "message ID")
        worker = self.load(worker_id)
        detail = self.run(["xmsg", "show", "--json", message_id])
        if detail.get("recipientHarness") != "pi" or detail.get("id") != message_id or detail.get("sessionId") != worker["address"].split("@")[0]:
            raise BridgeError("Message does not belong to this worker")
        transport = detail.get("outcome")
        receipt = self.root / worker_id / (message_id + ".json")
        result = {"message_id": message_id, "transport": transport,
                  "state": {"queued": "queued", "delivered": "acknowledged", "failed": "failed"}.get(transport, "unknown")}
        if receipt.exists():
            data = read_json(receipt)
            result["state"] = data["state"]
            if data["state"] == "done":
                result["summary"] = data["summary"]
        return result

    def stop(self, worker_id):
        worker = self.load(worker_id)
        self.live(worker)
        self.api("block.close", {"session_id": worker["session_id"], "block_id": worker["block_id"]})
        return {"worker_id": worker_id, "state": "closed"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    runtime = os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")
    parser.add_argument("--state-dir", type=Path, default=Path(runtime) / "rex-control-bridge")
    parser.add_argument("--server", default=f"unix://{runtime}/rex/server.sock")
    operations = parser.add_subparsers(dest="operation", required=True)
    operations.add_parser("list_workers")
    dispatch = operations.add_parser("dispatch_worker", help="start an isolated Pi worker without built-in tools")
    for flag in ("cwd", "profile", "xmsg-extension"):
        dispatch.add_argument("--" + flag, type=Path, required=True)
    dispatch.add_argument("--model")
    send = operations.add_parser("send_to_worker", help="read literal prompt from stdin")
    send.add_argument("worker_id")
    send.add_argument("--idempotency-key", required=True)
    summary = operations.add_parser("read_worker_summary")
    summary.add_argument("worker_id")
    summary.add_argument("message_id")
    stop = operations.add_parser("stop_worker", help="close the dedicated block, not just the current turn")
    stop.add_argument("worker_id")
    args = parser.parse_args()
    try:
        args.state_dir.mkdir(mode=0o700, exist_ok=True)
        if args.state_dir.is_symlink() or args.state_dir.stat().st_uid != os.getuid() or args.state_dir.stat().st_mode & 0o077:
            raise BridgeError("State directory must be private and owned by the current user")
        bridge = Bridge(args.state_dir, args.server)
        if args.operation == "list_workers":
            result = bridge.list()
        elif args.operation == "dispatch_worker":
            result = bridge.dispatch(args.cwd.resolve(), args.profile.resolve(), args.xmsg_extension.resolve(), args.model)
        elif args.operation == "send_to_worker":
            result = bridge.send(args.worker_id, args.idempotency_key, sys.stdin.read(12001))
        elif args.operation == "read_worker_summary":
            result = bridge.summary(args.worker_id, args.message_id)
        else:
            result = bridge.stop(args.worker_id)
        print(json.dumps(result))
        return 0
    except (BridgeError, OSError, ValueError, KeyError, IndexError, TypeError) as exc:
        print(json.dumps({"error": str(exc) if isinstance(exc, BridgeError) else "Invalid bridge state or service response"}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
