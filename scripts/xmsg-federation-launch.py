#!/usr/bin/env python3
"""Safe Tailscale mTLS federation launcher for `xmsg serve`.

Resolves the host's active Tailscale CGNAT IPv4 address (100.64.0.0/10),
verifies owner-only key permissions and `xmsg check-peers`, and execs `xmsg
serve` with federation flags. When credentials are not yet provisioned or
Tailscale is offline, degrades cleanly to local-only `xmsg serve` so local
cross-harness messaging never crash-loops.
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

CGNAT_NET = ipaddress.ip_network("100.64.0.0/10")
LOOPBACK_NET = ipaddress.ip_network("127.0.0.0/8")


def log(msg: str) -> None:
    print(f"xmsg-federation: {msg}", file=sys.stderr, flush=True)


def check_regular_file(path: Path, owner_only: bool = False) -> str | None:
    try:
        st = os.lstat(path)
    except OSError as err:
        return f"missing {path} ({err.strerror or err})"
    if stat.S_ISLNK(st.st_mode):
        return f"refusing symlink {path}"
    if not stat.S_ISREG(st.st_mode):
        return f"not a regular file: {path}"
    if st.st_uid != os.getuid():
        return f"{path} is owned by uid {st.st_uid}, expected {os.getuid()}"
    if owner_only and (st.st_mode & 0o077):
        return f"{path} must be mode 0600/0400 (got {oct(st.st_mode & 0o777)})"
    return None


def is_allowed_ip(raw: str, allow_loopback: bool) -> str | None:
    try:
        addr = ipaddress.ip_address(raw.strip())
    except ValueError:
        return None
    if not isinstance(addr, ipaddress.IPv4Address):
        return None
    if addr in CGNAT_NET or (allow_loopback and addr in LOOPBACK_NET):
        return str(addr)
    return None


def discover_tailscale_ip(allow_loopback: bool = False) -> str | None:
    override = os.environ.get("XMSG_TAILSCALE_IP", "").strip()
    if override:
        return is_allowed_ip(override, allow_loopback)

    ip_bin = shutil.which("ip") or ("/run/current-system/sw/bin/ip" if Path("/run/current-system/sw/bin/ip").is_file() else None)
    if ip_bin:
        res = subprocess.run(
            [ip_bin, "-j", "-4", "addr", "show", "dev", "tailscale0"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            try:
                ifaces = json.loads(res.stdout)
                for iface in ifaces if isinstance(ifaces, list) else []:
                    for info in iface.get("addr_info", []) if isinstance(iface, dict) else []:
                        cand = is_allowed_ip(str(info.get("local", "")), allow_loopback)
                        if cand:
                            return cand
            except ValueError:
                pass

    ts_bin = shutil.which("tailscale") or (
        "/run/current-system/sw/bin/tailscale"
        if Path("/run/current-system/sw/bin/tailscale").is_file()
        else None
    )
    if ts_bin:
        res = subprocess.run(
            [ts_bin, "ip", "-4"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
        if res.returncode == 0:
            for line in res.stdout.splitlines():
                cand = is_allowed_ip(line, allow_loopback)
                if cand:
                    return cand

    return None


def resolve_launch_args(
    xmsg_bin: str,
    port: int,
    cert_file: Path,
    key_file: Path,
    peers_file: Path,
    base_args: list[str],
    allow_loopback: bool = False,
) -> tuple[list[str], str | None]:
    for path, secret in ((cert_file, False), (key_file, True), (peers_file, False)):
        problem = check_regular_file(path, owner_only=secret)
        if problem:
            return [xmsg_bin, *base_args], f"credentials unavailable ({problem}); starting local-only bus"

    try:
        check = subprocess.run(
            [xmsg_bin, "check-peers", str(peers_file), "--fed-cert", str(cert_file)],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return [xmsg_bin, *base_args], "check-peers timed out; starting local-only bus"
    if check.returncode != 0:
        detail = (check.stderr or check.stdout).strip().splitlines()
        msg = detail[0] if detail else f"exit {check.returncode}"
        return [xmsg_bin, *base_args], f"peers validation failed ({msg}); starting local-only bus"

    try:
        ts_ip = discover_tailscale_ip(allow_loopback=allow_loopback)
    except subprocess.TimeoutExpired:
        return [xmsg_bin, *base_args], "Tailscale discovery timed out; starting local-only bus"
    if not ts_ip:
        return [xmsg_bin, *base_args], "no active Tailscale IPv4 (100.64.0.0/10); starting local-only bus"

    fed_args = [
        "--fed-listen",
        f"{ts_ip}:{port}",
        "--fed-cert",
        str(cert_file),
        "--fed-key",
        str(key_file),
        "--peers-file",
        str(peers_file),
    ]
    return [xmsg_bin, *base_args, *fed_args], None


def main(argv: list[str] | None = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    if "--" in raw:
        sep = raw.index("--")
        own, base_args = raw[:sep], raw[sep + 1 :]
    else:
        own, base_args = raw, ["serve"]

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--xmsg-bin", required=True)
    parser.add_argument("--port", type=int, default=7788)
    parser.add_argument("--cert", type=Path, required=True)
    parser.add_argument("--key", type=Path, required=True)
    parser.add_argument("--peers", type=Path, required=True)
    parser.add_argument("--allow-loopback-test", action="store_true")
    parser.add_argument("--print-cmd-json", action="store_true")
    args = parser.parse_args(own)

    if not 1 <= args.port <= 65535:
        log(f"invalid federation port: {args.port}")
        return 2

    cmd, fallback_reason = resolve_launch_args(
        xmsg_bin=args.xmsg_bin,
        port=args.port,
        cert_file=args.cert,
        key_file=args.key,
        peers_file=args.peers,
        base_args=base_args or ["serve"],
        allow_loopback=args.allow_loopback_test,
    )
    if fallback_reason:
        os.environ.pop("XMSG_FED_LISTEN", None)
        log(fallback_reason)
    else:
        listen_idx = cmd.index("--fed-listen") + 1
        log(f"mTLS federation enabled on {cmd[listen_idx]}")

    if args.print_cmd_json:
        print(json.dumps({"cmd": cmd, "fallback": fallback_reason}))
        return 0

    os.execv(cmd[0], cmd)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
