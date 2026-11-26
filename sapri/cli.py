import sys
import platform
import shutil
import subprocess
from pathlib import Path
import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

app = typer.Typer(
    name="sapri",
    help="SAPRI - Smart AI Notebook Environment",
    no_args_is_help=True
)

console = Console()


def show_banner():
    banner = """
   ███████╗ █████╗ ██████╗ ██████╗ ██╗
   ██╔════╝██╔══██╗██╔══██╗██╔══██╗██║
   ███████╗███████║██████╔╝██████╔╝██║
   ╚════██║██╔══██║██╔═══╝ ██╔══██╗██║
   ███████║██║  ██║██║     ██║  ██║██║
   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝  ╚═╝╚═╝
    """

    console.print(
        Panel(
            f"[bold green]{banner}[/bold green]"
            "[white]Smart AI Notebook Environment[/white]",
            border_style="green"
        )
    )


@app.command()
def start():
    show_banner()
    console.print("[green]SAPRI initialized successfully![/green]")
    console.print("[cyan]Environment: LOCAL[/cyan]")
    console.print("[yellow]AI Engine: Not connected[/yellow]")
    console.print("[yellow]Notebook Kernel: Not initialized[/yellow]")


@app.command()
def status():
    
    table = Table(title="SAPRI SYSTEM STATUS")

    table.add_column("Component")
    table.add_column("Status")

    table.add_row("Python", "Ready")
    table.add_row("CLI", "Ready")
    table.add_row("AI Engine", "Pending")
    table.add_row("Notebook Kernel", "Pending")

    console.print(table)


if __name__ == "__main__":
    app()


@app.command()
def doctor():
    """Check SAPRI development environment."""

    console.print(
        Panel(
            "SAPRI ENVIRONMENT DIAGNOSTICS",
            border_style="cyan"
        )
    )

    table = Table()

    table.add_column("Component", style="cyan")
    table.add_column("Status")

    # Python version
    python_version = platform.python_version()

    table.add_row(
        "Python",
        f"[green]{python_version}[/green]"
    )

    # Virtual environment
    is_venv = sys.prefix != sys.base_prefix

    table.add_row(
        "Virtual Environment",
        "[green]Active[/green]" if is_venv
        else "[red]Inactive[/red]"
    )

    # Operating system
    table.add_row(
        "Operating System",
        platform.system()
    )

    # NVIDIA GPU
    if shutil.which("nvidia-smi"):

        try:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=name",
                 "--format=csv,noheader"],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                gpu_name = result.stdout.strip()
                table.add_row(
                    "NVIDIA GPU",
                    f"[green]{gpu_name}[/green]"
                )
            else:
                table.add_row(
                    "NVIDIA GPU",
                    "[yellow]Driver unavailable[/yellow]"
                )

        except subprocess.TimeoutExpired:
            table.add_row(
                "NVIDIA GPU",
                "[red]Timeout[/red]"
            )

    else:
        table.add_row(
            "NVIDIA GPU",
            "[yellow]Not detected[/yellow]"
        )

    # Workspace
    workspace = Path("workspace")

    table.add_row(
        "Workspace",
        "[green]Available[/green]"
        if workspace.exists()
        else "[red]Missing[/red]"
    )

    console.print(table)
