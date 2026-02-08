import platform
from rich.console import Console
from rich.table import Table

console = Console()


def show_system_info():
    table = Table(title="System Information")

    table.add_column("Key", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("OS", platform.system())
    table.add_row("Release", platform.release())
    table.add_row("Version", platform.version())
    table.add_row("Architecture", platform.machine())

    console.print(table)
