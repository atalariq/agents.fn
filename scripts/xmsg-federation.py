#!/usr/bin/env python3
"""Pair hosts and launch `xmsg serve` with mTLS federation over Tailscale.

`launch` falls back to a local-only bus when credentials, peers, or Tailscale
are missing, so local messaging never crash-loops. `promote` restarts such a
bus once federation can work.
"""

from __future__ import annotations

import argparse
import errno
import hashlib
import ipaddress
import json
import os
import re
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

TAILSCALE_CGNAT = ipaddress.ip_network("100.64.0.0/10")
LOOPBACK_NET = ipaddress.ip_network("127.0.0.0/8")
ALLOWED_RIGHTS = frozenset({"send", "reply", "list"})
NODE_NAME_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,62}$")
BASE32_16_RE = re.compile(r"^[a-z2-7]{16}$", re.IGNORECASE)
PIN_RE = re.compile(r"^sha256:[0-9a-f]{64}$")


class FederationError(RuntimeError):
    """Raised when federation credentials, peers, or network preconditions fail."""


@dataclass(frozen=True)
class FederationPaths:
    config_dir: Path
    cert_file: Path
    key_file: Path
    peers_file: Path


def resolve_paths(
    config_dir: Path | None,
    cert_file: Path | None = None,
    key_file: Path | None = None,
    peers_file: Path | None = None,
) -> FederationPaths:
    base = (config_dir or (Path.home() / ".config" / "xmsg")).expanduser()
    return FederationPaths(
        config_dir=base,
        cert_file=(cert_file or (base / "fed.crt")).expanduser(),
        key_file=(key_file or (base / "fed.key")).expanduser(),
        peers_file=(peers_file or (base / "peers.json")).expanduser(),
    )


def paths_from(args: argparse.Namespace) -> FederationPaths:
    return resolve_paths(args.config_dir, args.cert_file, args.key_file, args.peers_file)


def validate_node_name(name: str) -> str:
    cleaned = name.strip()
    if not NODE_NAME_RE.match(cleaned) or BASE32_16_RE.match(cleaned):
        raise FederationError(
            f"invalid node name {name!r}: use letters, digits, '-' or '_' (no dots, not 16 base32 chars)"
        )
    return cleaned


def validate_ip_for_federation(raw_ip: str, *, allow_loopback: bool) -> str:
    try:
        addr = ipaddress.ip_address(raw_ip.strip())
    except ValueError as exc:
        raise FederationError(f"invalid IP address {raw_ip!r}") from exc
    if not isinstance(addr, ipaddress.IPv4Address):
        raise FederationError(f"expected IPv4 Tailscale address, got {raw_ip!r}")
    if addr in TAILSCALE_CGNAT:
        return str(addr)
    if allow_loopback and addr in LOOPBACK_NET:
        return str(addr)
    raise FederationError(
        f"IP {addr} is outside Tailscale CGNAT ({TAILSCALE_CGNAT})"
    )


def parse_host_port(address: str, *, allow_loopback: bool) -> str:
    host, sep, port_str = address.strip().rpartition(":")
    if not sep or not host or not port_str:
        raise FederationError(f"address {address!r} must be <ip>:<port>")
    validated_ip = validate_ip_for_federation(host, allow_loopback=allow_loopback)
    try:
        port = int(port_str, 10)
    except ValueError as exc:
        raise FederationError(f"invalid TCP port in {address!r}") from exc
    if not (1 <= port <= 65535):
        raise FederationError(f"TCP port out of range in {address!r}")
    return f"{validated_ip}:{port}"


def validate_cidrs(raw_cidrs: list[str], *, allow_loopback: bool) -> list[str]:
    validated: list[str] = []
    for item in raw_cidrs:
        text = item.strip()
        if not text:
            continue
        try:
            net = ipaddress.ip_network(text, strict=False)
        except ValueError as exc:
            raise FederationError(f"invalid CIDR {text!r}") from exc
        if not isinstance(net, ipaddress.IPv4Network):
            raise FederationError(f"only IPv4 Tailscale CIDRs are supported, got {text!r}")
        in_tailnet = net.subnet_of(TAILSCALE_CGNAT)
        in_loopback = allow_loopback and net.subnet_of(LOOPBACK_NET)
        if not (in_tailnet or in_loopback):
            raise FederationError(
                f"CIDR {net} must stay within Tailscale CGNAT ({TAILSCALE_CGNAT})"
            )
        validated.append(str(net))
    if not validated:
        raise FederationError("at least one allowed source CIDR is required")
    return validated


def open_regular_nofollow(path: Path, *, require_private_mode: bool = False) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags)
    except FileNotFoundError as exc:
        raise FederationError(f"missing {path}") from exc
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise FederationError(f"refusing symlink {path}") from exc
        raise FederationError(f"cannot open {path}: {exc.strerror}") from exc
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise FederationError(f"not a regular file: {path}")
        if info.st_uid != os.getuid():
            raise FederationError(f"{path} is owned by uid {info.st_uid}, expected {os.getuid()}")
        if require_private_mode and (info.st_mode & 0o077) != 0:
            mode = stat.S_IMODE(info.st_mode)
            raise FederationError(f"insecure mode {mode:04o} on {path} (expected 0600)")
        chunks: list[bytes] = []
        while True:
            block = os.read(fd, 65536)
            if not block:
                break
            chunks.append(block)
        return b"".join(chunks)
    finally:
        os.close(fd)


def atomic_write_bytes(path: Path, payload: bytes, mode: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise FederationError(f"refusing to overwrite symlink {path}")
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        os.fchmod(fd, mode)
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


def tool_output(name: str, *args: str) -> str:
    """Return a helper's stdout, or nothing when it is missing, fails, or hangs."""
    # User services on NixOS do not have the system profile on PATH.
    binary = shutil.which(name) or shutil.which(name, path="/run/current-system/sw/bin")
    if not binary:
        return ""
    try:
        proc = subprocess.run(
            [binary, *args], check=False, capture_output=True, text=True, timeout=5
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return proc.stdout if proc.returncode == 0 else ""


def tailscale_candidates() -> Iterator[str]:
    override = os.environ.get("XMSG_TAILSCALE_IP", "").strip()
    if override:
        yield override
        return
    # The interface is authoritative on Linux: the CLI can report an address
    # before the kernel assigns it. macOS has no tailscale0 and uses the CLI.
    try:
        links = json.loads(tool_output("ip", "-j", "-4", "addr", "show", "dev", "tailscale0"))
        yield from (info["local"] for link in links for info in link.get("addr_info", []))
    except (ValueError, KeyError, TypeError, AttributeError):
        pass
    yield from tool_output("tailscale", "ip", "-4").splitlines()


def detect_tailscale_ipv4() -> str | None:
    for candidate in tailscale_candidates():
        try:
            return validate_ip_for_federation(candidate, allow_loopback=False)
        except FederationError:
            continue
    return None


def compute_spki_pin(cert_file: Path, openssl_bin: str = "openssl") -> str:
    open_regular_nofollow(cert_file)
    pubkey = subprocess.run(
        [openssl_bin, "x509", "-in", str(cert_file), "-pubkey", "-noout"],
        check=False,
        capture_output=True,
    )
    if pubkey.returncode != 0:
        detail = pubkey.stderr.decode("utf-8", errors="replace").strip()
        raise FederationError(f"openssl x509 failed on {cert_file}: {detail}")
    der = subprocess.run(
        [openssl_bin, "pkey", "-pubin", "-outform", "DER"],
        input=pubkey.stdout,
        check=False,
        capture_output=True,
    )
    if der.returncode != 0:
        detail = der.stderr.decode("utf-8", errors="replace").strip()
        raise FederationError(f"openssl pkey DER conversion failed: {detail}")
    digest = hashlib.sha256(der.stdout).hexdigest()
    return f"sha256:{digest}"


def run_check_peers(xmsg_bin: str, peers_file: Path, cert_file: Path | None) -> None:
    cmd = [xmsg_bin, "check-peers", str(peers_file)]
    if cert_file is not None and cert_file.exists():
        cmd.extend(["--fed-cert", str(cert_file)])
    try:
        proc = subprocess.run(
            cmd,
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except OSError as exc:
        raise FederationError(f"failed to run {xmsg_bin} check-peers: {exc}") from exc
    except subprocess.TimeoutExpired as exc:
        raise FederationError(f"{xmsg_bin} check-peers timed out") from exc
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip() or f"exit {proc.returncode}"
        raise FederationError(f"xmsg check-peers rejected {peers_file}: {detail}")


def ensure_private_dir(directory: Path) -> None:
    if directory.is_symlink():
        raise FederationError(f"refusing symlink config directory {directory}")
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(directory, 0o700)


def cmd_init(args: argparse.Namespace) -> int:
    paths = resolve_paths(args.config_dir)
    node = validate_node_name(args.node or socket.gethostname().split(".", 1)[0])
    openssl_bin = shutil.which("openssl") or "openssl"
    ensure_private_dir(paths.config_dir)

    if args.force or not (paths.cert_file.exists() and paths.key_file.exists()):
        if paths.cert_file.is_symlink() or paths.key_file.is_symlink():
            raise FederationError("refusing symlink fed.crt or fed.key")
        with tempfile.TemporaryDirectory(dir=str(paths.config_dir), prefix=".init-") as tmp_dir:
            tmp_root = Path(tmp_dir)
            tmp_key = tmp_root / "fed.key"
            tmp_crt = tmp_root / "fed.crt"
            gen = subprocess.run(
                [
                    openssl_bin,
                    "req",
                    "-x509",
                    "-newkey",
                    "ed25519",
                    "-nodes",
                    "-days",
                    str(args.days),
                    "-keyout",
                    str(tmp_key),
                    "-out",
                    str(tmp_crt),
                    "-subj",
                    f"/CN={node}",
                    "-addext",
                    f"subjectAltName=DNS:{node}",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            if gen.returncode != 0:
                detail = (gen.stderr or gen.stdout).strip()
                raise FederationError(f"openssl certificate generation failed: {detail}")
            atomic_write_bytes(paths.key_file, tmp_key.read_bytes(), 0o600)
            atomic_write_bytes(paths.cert_file, tmp_crt.read_bytes(), 0o644)

    if not paths.peers_file.exists():
        atomic_write_bytes(
            paths.peers_file,
            (json.dumps({"peers": {}}, indent=2) + "\n").encode("utf-8"),
            0o600,
        )

    open_regular_nofollow(paths.key_file, require_private_mode=True)
    pin = compute_spki_pin(paths.cert_file, openssl_bin=openssl_bin)
    ts_ip = detect_tailscale_ipv4()
    endpoint = f"{ts_ip}:{args.port}" if ts_ip else f"<tailscale-ip>:{args.port}"
    payload = {
        "node": node,
        "cert_file": str(paths.cert_file),
        "key_file": str(paths.key_file),
        "peers_file": str(paths.peers_file),
        "tailscale_ip": ts_ip,
        "port": args.port,
        "pin": pin,
        "peer_command": f"xmsg-federation peer {node} {endpoint} {pin}",
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"node:         {node}")
        print(f"tailscale_ip: {ts_ip or '(offline)'}")
        print(f"pin:          {pin}")
        print(f"register on remote peers with:\n  {payload['peer_command']}")
    return 0


def load_peers_doc(peers_file: Path) -> dict[str, object]:
    if not peers_file.exists():
        return {"peers": {}}
    raw = open_regular_nofollow(peers_file).decode("utf-8")
    try:
        doc = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise FederationError(f"invalid JSON in {peers_file}: {exc}") from exc
    if not isinstance(doc, dict) or not isinstance(doc.get("peers", {}), dict):
        raise FederationError(f"{peers_file} must hold a JSON object with a 'peers' map")
    return doc


def cmd_peer(args: argparse.Namespace) -> int:
    paths = resolve_paths(args.config_dir)
    ensure_private_dir(paths.config_dir)
    peer_name = validate_node_name(args.name)
    address = parse_host_port(args.address, allow_loopback=args.allow_loopback)
    pin = args.pin.strip()
    if not PIN_RE.match(pin):
        raise FederationError(f"invalid SPKI pin {pin!r} (expected sha256:<64 hex chars>)")
    rights = [item.strip() for item in args.allow.split(",") if item.strip()]
    if not rights or any(item not in ALLOWED_RIGHTS for item in rights):
        raise FederationError(
            f"invalid --allow {args.allow!r}: choose from {sorted(ALLOWED_RIGHTS)}"
        )
    cidrs = validate_cidrs(args.from_cidr.split(","), allow_loopback=args.allow_loopback)

    doc = load_peers_doc(paths.peers_file)
    peers = dict(doc.get("peers", {}))  # type: ignore[arg-type]
    peers[peer_name] = {
        "address": address,
        "pin": pin,
        "allow": rights,
        "from": cidrs,
    }
    doc["peers"] = peers
    encoded = (json.dumps(doc, indent=2, sort_keys=True) + "\n").encode("utf-8")

    xmsg_bin = args.xmsg_bin or shutil.which("xmsg") or "xmsg"
    fd, tmp_name = tempfile.mkstemp(prefix=".peers.json.", dir=str(paths.config_dir))
    tmp_path = Path(tmp_name)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        run_check_peers(
            xmsg_bin,
            tmp_path,
            paths.cert_file if paths.cert_file.exists() else None,
        )
        os.replace(tmp_path, paths.peers_file)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise

    print(f"updated {paths.peers_file}: {peer_name} -> {address} ({pin[:23]}...)")
    return 0


def cmd_remove_peer(args: argparse.Namespace) -> int:
    paths = resolve_paths(args.config_dir)
    peer_name = validate_node_name(args.name)
    doc = load_peers_doc(paths.peers_file)
    peers = dict(doc.get("peers", {}))  # type: ignore[arg-type]
    if peer_name not in peers:
        raise FederationError(f"peer {peer_name!r} is not present in {paths.peers_file}")
    del peers[peer_name]
    doc["peers"] = peers
    encoded = (json.dumps(doc, indent=2, sort_keys=True) + "\n").encode("utf-8")
    xmsg_bin = args.xmsg_bin or shutil.which("xmsg") or "xmsg"
    if peers:
        fd, tmp_name = tempfile.mkstemp(prefix=".peers.json.", dir=str(paths.config_dir))
        tmp_path = Path(tmp_name)
        try:
            os.fchmod(fd, 0o600)
            with os.fdopen(fd, "wb") as handle:
                handle.write(encoded)
            run_check_peers(
                xmsg_bin,
                tmp_path,
                paths.cert_file if paths.cert_file.exists() else None,
            )
            os.replace(tmp_path, paths.peers_file)
        except BaseException:
            tmp_path.unlink(missing_ok=True)
            raise
    else:
        atomic_write_bytes(paths.peers_file, encoded, 0o600)
    print(f"removed peer {peer_name} from {paths.peers_file}")
    return 0


def inspect_launch_readiness(
    paths: FederationPaths,
    *,
    xmsg_bin: str,
    port: int,
    bind_ip: str | None,
    allow_loopback: bool,
) -> tuple[bool, str, str | None]:
    try:
        open_regular_nofollow(paths.cert_file)
        open_regular_nofollow(paths.key_file, require_private_mode=True)
        raw_peers = open_regular_nofollow(paths.peers_file).decode("utf-8")
    except FederationError as exc:
        return False, str(exc), None

    try:
        peers_doc = json.loads(raw_peers)
    except json.JSONDecodeError as exc:
        return False, f"invalid JSON in {paths.peers_file}: {exc}", None
    peers_map = peers_doc.get("peers") if isinstance(peers_doc, dict) else None
    if not isinstance(peers_map, dict) or not peers_map:
        return False, f"no peers configured in {paths.peers_file}", None

    chosen_ip = bind_ip or detect_tailscale_ipv4()
    if not chosen_ip:
        return False, "Tailscale IPv4 (100.64.0.0/10) unavailable", None
    try:
        validated_ip = validate_ip_for_federation(chosen_ip, allow_loopback=allow_loopback)
        run_check_peers(xmsg_bin, paths.peers_file, paths.cert_file)
    except FederationError as exc:
        return False, str(exc), None

    return True, "ready", f"{validated_ip}:{port}"


def service_listening(endpoint: str) -> bool:
    """Match the exact IPv4 LISTEN socket to the user service's main process."""
    host, port = endpoint.split(":")
    address = int.from_bytes(socket.inet_aton(host), sys.byteorder)
    local = f"{address:08X}:{int(port):04X}"
    try:
        pid = subprocess.check_output(
            ["systemctl", "--user", "show", "-p", "MainPID", "--value", "xmsg.service"],
            text=True,
            timeout=5,
        ).strip()
        if not pid.isdecimal() or pid == "0":
            return False
        proc = Path("/proc") / pid
        with (proc / "net/tcp").open() as table:
            for row in table:
                fields = row.split()
                if len(fields) > 9 and fields[1] == local and fields[3] == "0A":
                    target = f"socket:[{fields[9]}]"
                    for fd in (proc / "fd").iterdir():
                        try:
                            if os.readlink(fd) == target:
                                return True
                        except FileNotFoundError:
                            continue
    except (OSError, subprocess.SubprocessError) as exc:
        raise FederationError(f"cannot inspect xmsg listener: {exc}") from exc
    return False


def cmd_promote(args: argparse.Namespace) -> int:
    ready, _, endpoint = inspect_launch_readiness(
        paths_from(args),
        xmsg_bin=shutil.which("xmsg") or "xmsg",
        port=args.port,
        bind_ip=None,
        allow_loopback=False,
    )
    if not ready or not endpoint or service_listening(endpoint):
        return 0
    # Tailscale can report its IP before the kernel assigns it to the interface.
    with socket.socket() as probe:
        try:
            probe.bind((endpoint.split(":")[0], args.port))
        except OSError:
            return 0
    return subprocess.run(["systemctl", "--user", "try-restart", "xmsg.service"]).returncode


def cmd_status(args: argparse.Namespace) -> int:
    paths = paths_from(args)
    xmsg_bin = args.xmsg_bin or shutil.which("xmsg") or "xmsg"
    openssl_bin = shutil.which("openssl") or "openssl"
    pin: str | None = None
    if paths.cert_file.exists():
        try:
            pin = compute_spki_pin(paths.cert_file, openssl_bin=openssl_bin)
        except FederationError:
            pin = None
    peers: dict[str, object] = {}
    if paths.peers_file.exists():
        try:
            peers = dict(load_peers_doc(paths.peers_file).get("peers", {}))  # type: ignore[arg-type]
        except FederationError:
            peers = {}
    ts_ip = detect_tailscale_ipv4()
    launch_ready, reason, endpoint = inspect_launch_readiness(
        paths,
        xmsg_bin=xmsg_bin,
        port=args.port,
        bind_ip=ts_ip,
        allow_loopback=False,
    )
    listening = False
    if launch_ready and endpoint:
        try:
            listening = service_listening(endpoint)
            if not listening:
                reason = f"xmsg is not listening on {endpoint}"
        except FederationError as exc:
            reason = str(exc)
    listen = endpoint if listening else None
    doctor: dict[str, object] | None = None
    if shutil.which(xmsg_bin) or Path(xmsg_bin).is_file():
        proc = subprocess.run(
            [xmsg_bin, "doctor", "--json"],
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
        if proc.returncode == 0:
            try:
                doctor = json.loads(proc.stdout)
            except json.JSONDecodeError:
                doctor = None
    report = {
        "ready": listening,
        "launch_ready": launch_ready,
        "expected_listen": endpoint,
        "reason": reason,
        "listen": listen,
        "tailscale_ip": ts_ip,
        "pin": pin,
        "peers": sorted(peers.keys()),
        "doctor_endpoints_usable": doctor.get("endpoints_usable") if isinstance(doctor, dict) else None,
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"federation_ready: {listening} ({reason})")
        print(f"tailscale_ip:     {ts_ip or '(offline)'}")
        print(f"listen:           {listen or '(local-only)'}")
        print(f"pin:              {pin or '(uninitialized)'}")
        print(f"peers:            {', '.join(sorted(peers)) if peers else '(none)'}")
    return 0


def cmd_launch(args: argparse.Namespace) -> int:
    remainder = list(args.command)
    if remainder and remainder[0] == "--":
        remainder = remainder[1:]
    if len(remainder) < 2 or remainder[1] != "serve":
        raise FederationError("launch expects: -- <xmsg-binary> serve [args...]")

    xmsg_bin = remainder[0]
    paths = paths_from(args)
    ready, reason, listen = inspect_launch_readiness(
        paths,
        xmsg_bin=xmsg_bin,
        port=args.port,
        bind_ip=args.bind_ip,
        allow_loopback=args.allow_loopback,
    )
    final_cmd = list(remainder)
    if ready and listen is not None:
        print(f"xmsg-federation: mTLS federation active on {listen}", file=sys.stderr, flush=True)
        final_cmd.extend(
            [
                "--fed-listen",
                listen,
                "--fed-cert",
                str(paths.cert_file),
                "--fed-key",
                str(paths.key_file),
                "--peers-file",
                str(paths.peers_file),
            ]
        )
    else:
        os.environ.pop("XMSG_FED_LISTEN", None)
        print(f"xmsg-federation: local-only mode ({reason})", file=sys.stderr, flush=True)

    os.execvp(final_cmd[0], final_cmd)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="subcommand", required=True)

    files = argparse.ArgumentParser(add_help=False)
    files.add_argument("--config-dir", type=Path, help="Config directory (default: ~/.config/xmsg)")
    files.add_argument("--cert-file", type=Path, help="Certificate path override")
    files.add_argument("--key-file", type=Path, help="Private key path override")
    files.add_argument("--peers-file", type=Path, help="Peers JSON path override")
    files.add_argument("--port", type=int, default=7788, help="Federation TCP port (default: 7788)")

    p_init = sub.add_parser("init", help="Generate Ed25519 mTLS identity and print SPKI pin")
    p_init.add_argument("--node", help="Node CN / nickname (default: short hostname)")
    p_init.add_argument("--config-dir", type=Path, help="Config directory (default: ~/.config/xmsg)")
    p_init.add_argument("--port", type=int, default=7788, help="Federation TCP port (default: 7788)")
    p_init.add_argument("--days", type=int, default=3650, help="Certificate lifetime in days")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing fed.crt and fed.key")
    p_init.add_argument("--json", action="store_true", help="Emit JSON summary")
    p_init.set_defaults(handler=cmd_init)

    p_peer = sub.add_parser("peer", help="Add or update a pinned Tailscale peer atomically")
    p_peer.add_argument("name", help="Peer node nickname (e.g. vps, laptop)")
    p_peer.add_argument("address", help="Peer Tailscale endpoint (<100.x.y.z>:7788)")
    p_peer.add_argument("pin", help="Peer SPKI pin (sha256:<64 hex chars>)")
    p_peer.add_argument("--allow", default="send,reply,list", help="Comma-separated permissions")
    p_peer.add_argument("--from-cidr", default="100.64.0.0/10", help="Allowed source CIDRs")
    p_peer.add_argument("--config-dir", type=Path, help="Config directory (default: ~/.config/xmsg)")
    p_peer.add_argument("--xmsg-bin", help="Explicit xmsg binary for check-peers validation")
    p_peer.add_argument("--allow-loopback", action="store_true", help="Allow 127.0.0.0/8 for local tests")
    p_peer.set_defaults(handler=cmd_peer)

    p_rm = sub.add_parser("remove-peer", help="Remove a peer from peers.json")
    p_rm.add_argument("name", help="Peer node nickname")
    p_rm.add_argument("--config-dir", type=Path, help="Config directory (default: ~/.config/xmsg)")
    p_rm.add_argument("--xmsg-bin", help="Explicit xmsg binary for check-peers validation")
    p_rm.set_defaults(handler=cmd_remove_peer)

    p_status = sub.add_parser("status", parents=[files], help="Inspect credentials, Tailscale IP, and peers")
    p_status.add_argument("--xmsg-bin", help="Explicit xmsg binary")
    p_status.add_argument("--json", action="store_true", help="Emit JSON status")
    p_status.set_defaults(handler=cmd_status)

    p_promote = sub.add_parser(
        "promote", parents=[files], help="Restart a local-only xmsg.service once federation can work (systemd)"
    )
    p_promote.set_defaults(handler=cmd_promote)

    p_launch = sub.add_parser("launch", parents=[files], help="Check federation and exec xmsg serve")
    p_launch.add_argument("--bind-ip", help="Explicit IPv4 bind override")
    p_launch.add_argument("--allow-loopback", action="store_true", help="Allow 127.0.0.0/8 for local tests")
    p_launch.add_argument("command", nargs=argparse.REMAINDER, help="-- <xmsg> serve [args...]")
    p_launch.set_defaults(handler=cmd_launch)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.handler(args)
    except FederationError as exc:
        print(f"xmsg-federation: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
