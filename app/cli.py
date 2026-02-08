from rich.console import Console
from rich.panel import Panel

from app.network import (
    ping_host,
    traceroute_host,
    show_network_interfaces,
    realtime_traffic_monitor
)
from app.system import show_system_info

console = Console()


def show_menu():
    menu_text = (
        "[bold cyan]1.[/bold cyan] Ping host\n"
        "[bold cyan]2.[/bold cyan] Traceroute host\n"
        "[bold cyan]3.[/bold cyan] System information\n"
        "[bold cyan]4.[/bold cyan] Network interfaces\n"
        "[bold cyan]5.[/bold cyan] Real-time traffic monitor\n"
        "[bold red]0.[/bold red] Exit"
    )

    console.print(
        Panel(
            menu_text,
            title="[bold green]Linux Network CLI Tool[/bold green]",
            border_style="green"
        )
    )


def run_cli():
    while True:
        show_menu()
        choice = console.input("\n[bold yellow]Select option[/bold yellow]: ")

        if choice == "1":
            host = console.input("Enter host (e.g. google.com): ")
            ping_host(host)

        elif choice == "2":
            host = console.input("Enter host (e.g. 8.8.8.8): ")
            traceroute_host(host)

        elif choice == "3":
            show_system_info()

        elif choice == "4":
            show_network_interfaces()

        elif choice == "5":
            realtime_traffic_monitor()

        elif choice == "0":
            console.print("\n[bold red]Exiting...[/bold red]")
            break

        else:
            console.print("[bold red]Invalid option![/bold red]")

        console.input("\nPress Enter to return to menu...")
