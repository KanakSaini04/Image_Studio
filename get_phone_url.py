#!/usr/bin/env python3
"""
Auto-detect active local IPv4 addresses for Image Studio phone access.
Works across Wi-Fi, Ethernet, Windows Mobile Hotspot, and USB tethering.
No hardcoded IP addresses and no external dependencies.
"""

from __future__ import annotations

import json
import re
import socket
import subprocess
import sys

DEFAULT_PORT = 8090


def _primary_route_ip() -> str | None:
    """Ask the OS routing table which local IPv4 is used for outbound traffic."""
    for target in (("8.8.8.8", 80), ("1.1.1.1", 80)):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.settimeout(0.5)
            sock.connect(target)
            ip = sock.getsockname()[0]
            if ip and not ip.startswith(("127.", "169.254.")):
                return ip
        except OSError:
            pass
        finally:
            sock.close()
    return None


def _windows_adapters() -> list[tuple[str, str]]:
    """Parse ipconfig output on Windows for (adapter_name, ipv4) pairs."""
    if sys.platform != "win32":
        return []
    try:
        out = subprocess.check_output(
            ["ipconfig"], text=True, encoding="utf-8", errors="replace", timeout=5
        )
    except Exception:
        return []

    results: list[tuple[str, str]] = []
    adapter = "Network"
    for raw_line in out.splitlines():
        line = raw_line.rstrip()
        if line and not line[0].isspace() and line.endswith(":"):
            name = line[:-1].strip()
            for prefix in ("Ethernet adapter ", "Wireless LAN adapter "):
                if name.startswith(prefix):
                    name = name[len(prefix):]
            adapter = name or "Network"
            continue
        if "IPv4" in line:
            match = re.search(r"(\d{1,3}(?:\.\d{1,3}){3})", line)
            if match:
                ip = match.group(1)
                if not ip.startswith(("127.", "169.254.")):
                    results.append((adapter, ip))
    return results


def _fallback_hostname_ips() -> list[tuple[str, str]]:
    results: list[tuple[str, str]] = []
    try:
        _, _, ips = socket.gethostbyname_ex(socket.gethostname())
        for ip in ips:
            if ip and not ip.startswith(("127.", "169.254.")):
                results.append(("Host", ip))
    except OSError:
        pass
    return results


def _make_url(host: str, port: int) -> str:
    return "http" + "://" + f"{host}:{port}"


def get_phone_urls(port: int = DEFAULT_PORT) -> list[dict]:
    """Return a deduplicated list of reachable LAN URLs for phones/tablets."""
    primary_ip = _primary_route_ip()
    pairs = _windows_adapters() or _fallback_hostname_ips()

    seen: set[str] = set()
    entries: list[dict] = []

    for name, ip in pairs:
        if ip in seen:
            continue
        seen.add(ip)
        entries.append({
            "name": name,
            "ip": ip,
            "url": _make_url(ip, port),
            "primary": (ip == primary_ip),
        })

    if primary_ip and primary_ip not in seen:
        entries.insert(0, {
            "name": "Primary",
            "ip": primary_ip,
            "url": _make_url(primary_ip, port),
            "primary": True,
        })

    if entries and not any(e["primary"] for e in entries):
        entries[0]["primary"] = True

    entries.sort(key=lambda e: (not e["primary"], e["name"].lower()))
    return entries


def main() -> int:
    port = DEFAULT_PORT
    as_json = False
    for arg in sys.argv[1:]:
        if arg == "--json":
            as_json = True
        elif arg.isdigit():
            port = int(arg)

    urls = get_phone_urls(port)
    if as_json:
        print(json.dumps({"port": port, "urls": urls}, indent=2))
        return 0

    print(f"PC URL: {_make_url('localhost', port)}")
    if not urls:
        print("Phone URL: No active network IPv4 found.")
        return 1
    for item in urls:
        tag = " (primary)" if item["primary"] else ""
        print(f"Phone URL [{item['name']}]{tag}: {item['url']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
