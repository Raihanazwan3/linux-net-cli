import subprocess
import re
import time
import os

from rich.console import Console
from rich.table import Table
from rich.live import Live

console = Console()


# ------------------------
# BASIC NETWORK COMMANDS
# ------------------------

def ping_host(host):
    console.print(f"[bold green]Pinging {host}...[/bold green]\n")

    process = subprocess.Popen(
        ["ping", "-c", "4", host],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    for line in process.stdout:
        console.print(line.strip())


def traceroute_host(host):
    console.print(f"[bold yellow]Traceroute to {host}...[/bold yellow]\n")

    process = subprocess.Popen(
        ["traceroute", host],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    for line in process.stdout:
        console.print(line.strip())


# ------------------------
# NETWORK INTERFACES
# ------------------------

def show_network_interfaces():
    addr_output = subprocess.check_output(["ip", "addr"], text=True)
    link_output = subprocess.check_output(["ip", "-s", "link"], text=True)

    interfaces = {}

    # Parse IP & status
    current = None
    for line in addr_output.splitlines():
        if re.match(r"\d+:\s", line):
            current = line.split(":")[1].strip().split("@")[0]
            interfaces[current] = {
                "status": "UP" if "UP" in line else "DOWN",
                "ip": "-",
                "rx": 0,
                "tx": 0
            }
        elif "inet " in line and current:
            interfaces[current]["ip"] = line.strip().split()[1]

    # Parse RX / TX
    current = None
    for line in link_output.splitlines():
        if re.match(r"\d+:\s", line):
            current = line.split(":")[1].strip().split("@")[0]
        elif current and re.match(r"\s+\d+", line):
            values = line.strip().split()
            interfaces[current]["rx"] = int(values[0])
            interfaces[current]["tx"] = int(values[4])

    table = Table(title="Network Interfaces")

    table.add_column("Interface", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("IP Address", style="yellow")
    table.add_column("RX (MB)", justify="right")
    table.add_column("TX (MB)", justify="right")

    for iface, data in interfaces.items():
        table.add_row(
            iface,
            data["status"],
            data["ip"],
            f"{data['rx'] / (1024**2):.2f}",
            f"{data['tx'] / (1024**2):.2f}"
        )

    console.print(table)


# ------------------------
# REAL-TIME TRAFFIC MONITOR
# ------------------------

def read_net_bytes():
    stats = {}
    base = "/sys/class/net"

    for iface in os.listdir(base):
        try:
            with open(f"{base}/{iface}/statistics/rx_bytes") as f:
                rx = int(f.read())
            with open(f"{base}/{iface}/statistics/tx_bytes") as f:
                tx = int(f.read())
            stats[iface] = (rx, tx)
        except FileNotFoundError:
            continue

    return stats


def realtime_traffic_monitor(interval=1):
    console.print("[bold green]Press CTRL+C to stop[/bold green]\n")

    prev = read_net_bytes()
    time.sleep(interval)

    try:
        with Live(refresh_per_second=2) as live:
            while True:
                curr = read_net_bytes()
                table = Table(title="Real-time Network Traffic (KB/s)")

                table.add_column("Interface", style="cyan")
                table.add_column("RX (KB/s)", justify="right")
                table.add_column("TX (KB/s)", justify="right")

                for iface in curr:
                    if iface in prev:
                        rx_rate = (curr[iface][0] - prev[iface][0]) / 1024
                        tx_rate = (curr[iface][1] - prev[iface][1]) / 1024
                        table.add_row(
                            iface,
                            f"{max(rx_rate, 0):.2f}",
                            f"{max(tx_rate, 0):.2f}"
                        )

                live.update(table)
                prev = curr
                time.sleep(interval)

    except KeyboardInterrupt:
        console.print("\n[bold red]Stopped[/bold red]")
