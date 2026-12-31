#!/usr/bin/env python3
"""Checks for scripts/xmsg-federation.py: address guard, launch fallback, promotion, live mTLS."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import mock_open, patch

SCRIPT = Path(__file__).resolve().parent.parent / "scripts/xmsg-federation.py"
spec = importlib.util.spec_from_file_location("xmsg_federation", SCRIPT)
assert spec and spec.loader
fed = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = fed
spec.loader.exec_module(fed)

XMSG = os.environ.get("XMSG_BIN") or shutil.which("xmsg")
ENDPOINT = "100.64.0.1:7788"


def fake_tools(**outputs: str):
    return patch.object(fed, "tool_output", side_effect=lambda name, *_: outputs.get(name, ""))


class Discovery(unittest.TestCase):
    def detect(self, override: str = "", **outputs: str) -> str | None:
        with patch.dict(os.environ, XMSG_TAILSCALE_IP=override), fake_tools(**outputs):
            return fed.detect_tailscale_ipv4()

    def test_sources(self) -> None:
        link = json.dumps([{"addr_info": [{"local": "100.88.1.2"}]}])
        self.assertEqual(self.detect(ip=link, tailscale="100.99.0.1\n"), "100.88.1.2")
        for broken in ("", "not json", "[]", "[{}]", '[{"addr_info": [{}]}]', "[1]", "{}", "null"):
            self.assertEqual(self.detect(ip=broken, tailscale="100.99.0.1\n"), "100.99.0.1", broken)
        self.assertIsNone(self.detect())

    def test_never_binds_outside_the_tailnet(self) -> None:
        lan = json.dumps([{"addr_info": [{"local": "192.168.1.10"}]}])
        self.assertIsNone(self.detect(ip=lan, tailscale="0.0.0.0\n127.0.0.1\nfd7a::1\n"))
        self.assertIsNone(self.detect(override="192.168.1.10", tailscale="100.99.0.1\n"))
        self.assertEqual(self.detect(override="100.88.1.2"), "100.88.1.2")

    def test_hung_tool_counts_as_missing(self) -> None:
        with (
            patch.object(fed.shutil, "which", return_value="/bin/ip"),
            patch.object(fed.subprocess, "run", side_effect=subprocess.TimeoutExpired("ip", 5)),
        ):
            self.assertEqual(fed.tool_output("ip"), "")


class Launch(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="xmsg-fed-")
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.xmsg = self.dir / "xmsg"
        self.xmsg.write_text("#!/bin/sh\nexit 0\n")
        self.xmsg.chmod(0o755)

    def launch(self) -> tuple[list[str], str, bool]:
        env = {"XMSG_TAILSCALE_IP": "100.88.1.2", "XMSG_FED_LISTEN": "0.0.0.0:1"}
        with (
            patch.dict(os.environ, env),
            patch.object(fed.os, "execvp") as execvp,
            contextlib.redirect_stderr(io.StringIO()) as log,
        ):
            fed.main(["launch", "--config-dir", str(self.dir), "--", str(self.xmsg), "serve", "--x"])
            return execvp.call_args.args[1], log.getvalue(), "XMSG_FED_LISTEN" in os.environ

    def assert_local(self, reason: str) -> None:
        cmd, log, inherited = self.launch()
        self.assertEqual(cmd, [str(self.xmsg), "serve", "--x"])
        self.assertIn(reason, log)
        self.assertFalse(inherited)

    def test_falls_back_until_everything_is_ready(self) -> None:
        self.assert_local("missing")
        key = self.dir / "fed.key"
        (self.dir / "fed.crt").write_text("CERT")
        key.write_text("KEY")
        key.chmod(0o644)
        peers = self.dir / "peers.json"
        peers.write_text('{"peers": {}}')
        self.assert_local("insecure mode")
        key.chmod(0o600)
        self.assert_local("no peers configured")
        peers.write_text('{"peers": {"vps": {}}}')
        with patch.object(fed.os, "getuid", return_value=os.getuid() + 1):
            self.assert_local("owned by uid")
        cmd, _, _ = self.launch()
        self.assertEqual(cmd[:5], [str(self.xmsg), "serve", "--x", "--fed-listen", "100.88.1.2:7788"])
        self.xmsg.write_text("#!/bin/sh\necho bad pin >&2; exit 1\n")
        self.assert_local("bad pin")


class Promote(unittest.TestCase):
    def test_restarts_only_a_local_bus_that_can_federate(self) -> None:
        address = int.from_bytes(socket.inet_aton("100.64.0.1"), sys.byteorder)
        tcp = f"0: {address:08X}:1E6C 00000000:0000 0A 0:0 0:0 0 1000 0 456\n"
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(fed, "inspect_launch_readiness") as preflight,
            patch.object(fed, "detect_tailscale_ipv4", return_value=None),
            patch.object(fed.shutil, "which", return_value=None),
            patch.object(fed.subprocess, "check_output", return_value="123"),
            patch.object(fed.subprocess, "run") as restart,
            patch.object(Path, "open", mock_open(read_data=tcp)),
            patch.object(Path, "iterdir", return_value=[Path("/proc/123/fd/4")]),
            patch.object(os, "readlink", return_value="socket:[789]") as readlink,
            patch.object(socket, "socket") as probe,
        ):
            options = ["--config-dir", directory]

            def status() -> dict:
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(fed.main(["status", "--json", *options]), 0)
                return json.loads(output.getvalue())

            preflight.return_value = (False, "offline", None)
            self.assertEqual(fed.main(["promote", *options]), 0)
            restart.assert_not_called()

            preflight.return_value = (True, "ready", ENDPOINT)
            before = status()
            self.assertTrue(before["launch_ready"])
            self.assertFalse(before["ready"])
            self.assertEqual(before["expected_listen"], ENDPOINT)

            bind = probe.return_value.__enter__.return_value.bind
            bind.side_effect = OSError("address not yet assigned")
            self.assertEqual(fed.main(["promote", *options]), 0)
            restart.assert_not_called()

            bind.side_effect = None
            restart.return_value.returncode = 0
            self.assertEqual(fed.main(["promote", *options]), 0)
            restart.assert_called_once_with(["systemctl", "--user", "try-restart", "xmsg.service"])

            readlink.return_value = "socket:[456]"
            self.assertEqual(status()["listen"], ENDPOINT)
            self.assertEqual(fed.main(["promote", *options]), 0)
            restart.assert_called_once()


@unittest.skipUnless(XMSG and shutil.which("openssl"), "needs xmsg and openssl")
class Live(unittest.TestCase):
    """Two real buses on loopback, paired with the script's own commands."""

    def script(self, *args: str, ok: bool = True) -> subprocess.CompletedProcess[str]:
        res = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)
        self.assertEqual(res.returncode == 0, ok, res.stderr)
        return res

    def serve(self, root: Path, *options: str) -> dict[str, str]:
        runtime = root / "runtime"
        runtime.mkdir(parents=True, mode=0o700)
        env = {k: v for k, v in os.environ.items() if not k.startswith("XMSG_")}
        env.update(
            HOME=str(root),
            XDG_RUNTIME_DIR=str(runtime),
            XDG_STATE_HOME=str(root / "state"),
            XDG_CONFIG_HOME=str(root / "config"),
        )
        config = str(root / "config/xmsg")
        proc = subprocess.Popen(
            [sys.executable, str(SCRIPT), "launch", "--config-dir", config, *options, "--", XMSG, "serve"],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.addCleanup(proc.wait, 10)
        self.addCleanup(proc.terminate)
        for _ in range(100):
            if {"http.sock", "agent.sock"} <= {p.name for p in runtime.glob("*/*.sock")}:
                return env
            self.assertIsNone(proc.poll(), "xmsg exited early")
            time.sleep(0.1)
        self.fail("xmsg sockets did not appear")

    def listing(self, env: dict[str, str], *args: str) -> dict:
        res = subprocess.run(
            [str(XMSG), "list", *args, "--json"], env=env, check=True, capture_output=True, text=True, timeout=10
        )
        return json.loads(res.stdout)

    def test_unprovisioned_bus_serves_locally(self) -> None:
        with tempfile.TemporaryDirectory(prefix="xmsg-") as directory:
            env = self.serve(Path(directory) / "solo")
            self.assertEqual(self.listing(env)["recipients"], [])
            self.doCleanups()

    def test_two_nodes_reach_each_other(self) -> None:
        with tempfile.TemporaryDirectory(prefix="xmsg-") as directory:
            nodes = {}
            for name in ("laptop", "vps"):
                with socket.socket() as sock:
                    sock.bind(("127.0.0.1", 0))
                    port = str(sock.getsockname()[1])
                config = str(Path(directory) / name / "config/xmsg")
                meta = json.loads(
                    self.script("init", "--node", name, "--config-dir", config, "--port", port, "--json").stdout
                )
                nodes[name] = (config, f"127.0.0.1:{port}", meta["pin"], port)

            _, address, pin, _ = nodes["vps"]
            refused = self.script("peer", "vps", address, pin, "--config-dir", nodes["laptop"][0], ok=False)
            self.assertIn("Tailscale CGNAT", refused.stderr)

            loopback = ["--from-cidr", "127.0.0.1/32", "--allow-loopback", "--xmsg-bin", str(XMSG)]
            for local, remote in (("laptop", "vps"), ("vps", "laptop")):
                _, address, pin, _ = nodes[remote]
                self.script("peer", remote, address, pin, "--config-dir", nodes[local][0], *loopback)

            envs = {
                name: self.serve(
                    Path(directory) / name, "--port", node[3], "--bind-ip", "127.0.0.1", "--allow-loopback"
                )
                for name, node in nodes.items()
            }
            for _ in range(30):
                states = {n["node"]: n["status"] for n in self.listing(envs["laptop"], "--node", "vps")["nodes"]}
                if states.get("vps") == "ok":
                    break
                time.sleep(0.2)
            self.assertEqual(states.get("vps"), "ok")
            self.doCleanups()


if __name__ == "__main__":
    unittest.main()
