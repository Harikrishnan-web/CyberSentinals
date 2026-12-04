"""Read local TCP metadata. No packet capture, DNS lookup or network probing."""
import ipaddress
import os
import subprocess
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

def summarize(text, timestamp):
    groups = defaultdict(list)
    total = 0
    for line in text.splitlines():
        fields = line.split()
        if len(fields) != 5 or fields[0] != "TCP" or not fields[4].isdigit():
            continue
        host, _, port = fields[2].rpartition(":")
        try:
            address = ipaddress.ip_address(host.strip("[]"))
            number = int(port)
        except ValueError:
            continue
        if address.is_unspecified or address.is_loopback or not number:
            continue
        groups[fields[4]].append((str(address), number, fields[3]))
        total += 1
    rows, alerts = [], []
    for pid, sockets in groups.items():
        peers = len({s[0] for s in sockets})
        ports = len({s[1] for s in sockets})
        pending = sum(s[2] == "SYN_SENT" for s in sockets)
        rows.append(dict(PID=pid, Connections=len(sockets), Peers=peers, Ports=ports, Pending=pending))
        if pending >= 8 or ports >= 12:
            high = pending >= 20 or (ports >= 12 and pending >= 8)
            alerts.append(dict(id="pid-"+pid, source="Windows TCP" if os.name == "nt" else "Local TCP", context="device",
                severity="High" if high else "Medium", candidate="Undetermined",
                evidence=f"At {timestamp}, PID {pid} had {len(sockets)} TCP entries across {peers} remote addresses and {ports} remote ports, with {pending} in SYN_SENT."))
    return sorted(rows,key=lambda r:-r["Connections"]), sorted(alerts,key=lambda a:a["severity"]!="High"), total

def snapshot():
    if os.name != "nt":
        try:
            import psutil
            sockets = psutil.net_connections(kind="tcp")
        except ImportError as exc:
            raise OSError("Install the project requirements to enable the local TCP monitor.") from exc
        except psutil.AccessDenied as exc:
            raise OSError("This operating system restricts access to the local TCP table.") from exc
        lines = [
            f"TCP local {entry.raddr.ip}:{entry.raddr.port} {entry.status} {entry.pid}"
            for entry in sockets if entry.raddr and entry.pid is not None
        ]
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        return stamp, summarize("\n".join(lines), stamp)
    program = Path(os.environ["SystemRoot"])/"System32/netstat.exe"
    proc = subprocess.run([str(program), "-ano"],capture_output=True,
        timeout=8,check=True,encoding="ascii",errors="replace",creationflags=subprocess.CREATE_NO_WINDOW)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return stamp, summarize(proc.stdout,stamp)

