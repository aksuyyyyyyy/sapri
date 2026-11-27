
import sys
import platform
import shutil
import subprocess
import time
from pathlib import Path

import typer

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.live import Live
from rich.text import Text
from rich.align import Align

from sapri.core.assistant import AIAssistant

from sapri.database.db import (
    list_conversations,
    get_latest_conversation,
    get_conversation,
    get_messages,
    rename_conversation,
    delete_conversation,
    search_conversations,
)

from sapri.document_intelligence.pdf_reader import prepare_pdf
from sapri.document_intelligence.image_reader import prepare_image
from sapri.document_intelligence.clipboard_reader import (
    capture_clipboard_image,
)

from sapri.input_handler import (
    TerminalInput,
    detect_attachment,
)


# =====================================
# APPLICATION CONFIGURATION
# =====================================

app = typer.Typer(
    name="sapri",
    help="SAPRI - Smart AI Notebook Environment",
    no_args_is_help=True,
)

console = Console()


# =====================================
# SAPRI STARTUP ANIMATION
# =====================================

def build_startup_screen(step: int, progress: int, status: str):
    """Build one frame of SAPRI's minimal startup animation."""
    logo = Text()
    logo.append("S A P R I"[:step], style="bold bright_cyan")
    logo.append("_" if step < len("S A P R I") else "", style="bright_cyan")

    subtitle = Text("SMART AI ASSISTANT", style="bold white")
    tagline = Text(
        "Smart AI-Powered Research & Programming Interface",
        style="dim white",
    )

    bar_width = 30
    filled = int(bar_width * progress / 100)
    bar = Text()
    bar.append("━" * filled, style="bright_cyan")
    bar.append("━" * (bar_width - filled), style="grey30")
    bar.append(f"  {progress:3d}%", style="bold bright_cyan")

    body = Table.grid(padding=(0, 1))
    body.add_row(Align.center(logo))
    body.add_row(Align.center(subtitle))
    body.add_row(Align.center(tagline))
    body.add_row(Text(""))
    body.add_row(Align.center(bar))
    body.add_row(Align.center(Text(status, style="white")))

    return Panel(
        Align.center(body, vertical="middle"),
        title="[bold bright_cyan]SAPRI / SYSTEM BOOT[/bold bright_cyan]",
        subtitle="[dim]LOCAL AI ENVIRONMENT[/dim]",
        border_style="bright_cyan",
        padding=(1, 3),
    )


def show_startup_animation():
    """Play a short, minimal boot sequence before interactive chat."""
    stages = [
        (12, "Initializing Python runtime..."),
        (28, "Resolving SAPRI workspace..."),
        (46, "Preparing document intelligence..."),
        (64, "Loading conversation interface..."),
        (82, "Configuring OpenRouter provider..."),
        (100, "SAPRI startup complete."),
    ]

    with Live(
        build_startup_screen(0, 0, "Starting SAPRI..."),
        console=console,
        refresh_per_second=20,
        transient=True,
    ) as live:
        for index, (progress, status) in enumerate(stages, start=1):
            for frame in range(1, 4):
                reveal = min(len("S A P R I"), index + frame)
                live.update(
                    build_startup_screen(
                        reveal,
                        min(100, progress - 3 + frame),
                        status,
                    )
                )
                time.sleep(0.22)

    console.print(
        Panel(
            "[bold bright_cyan]SAPRI is ready.[/bold bright_cyan]\n"
            "[white]Your AI workspace is ready for a new conversation.[/white]",
            border_style="bright_cyan",
            padding=(0, 2),
        )
    )


def show_banner():
    """Display the compact SAPRI identity banner for the start command."""
    console.print(
        Panel(
            "[bold bright_cyan]S A P R I[/bold bright_cyan]\n"
            "[bold white]SMART AI ASSISTANT[/bold white]\n"
            "[dim]Smart AI-Powered Research & Programming Interface[/dim]",
            border_style="bright_cyan",
            padding=(1, 3),
        )
    )


# =====================================
# START COMMAND
# =====================================

@app.command()
def start():
    """Initialize SAPRI."""

    show_banner()

    console.print("[green]SAPRI initialized successfully![/green]")
    console.print("[cyan]Environment: LOCAL[/cyan]")
    console.print("[yellow]AI Engine: OpenRouter[/yellow]")
    console.print("[yellow]Notebook Kernel: Not initialized[/yellow]")


# =====================================
# STATUS COMMAND
# =====================================

@app.command()
def status():
    """Display SAPRI system status."""

    table = Table(title="SAPRI SYSTEM STATUS")

    table.add_column("Component")
    table.add_column("Status")

    table.add_row("Python", "Ready")
    table.add_row("CLI", "Ready")
    table.add_row("AI Engine", "OpenRouter")
    table.add_row("Notebook Kernel", "Pending")

    console.print(table)


# =====================================
# DOCTOR COMMAND
# =====================================

@app.command()
def doctor():
    """Check SAPRI development environment."""

    console.print(
        Panel(
            "SAPRI ENVIRONMENT DIAGNOSTICS",
            border_style="cyan",
        )
    )

    table = Table()

    table.add_column("Component", style="cyan")
    table.add_column("Status")

    # Python version
    python_version = platform.python_version()

    table.add_row(
        "Python",
        f"[green]{python_version}[/green]",
    )

    # Virtual environment
    is_venv = sys.prefix != sys.base_prefix

    table.add_row(
        "Virtual Environment",
        "[green]Active[/green]" if is_venv
        else "[red]Inactive[/red]",
    )

    # Operating system
    table.add_row(
        "Operating System",
        platform.system(),
    )

    # NVIDIA GPU
    if shutil.which("nvidia-smi"):
        try:
            result = subprocess.run(
                [
                    "nvidia-smi",
                    "--query-gpu=name",
                    "--format=csv,noheader",
                ],
                capture_output=True,
                text=True,
                timeout=10,
            )

            if result.returncode == 0:
                gpu_name = result.stdout.strip()

                table.add_row(
                    "NVIDIA GPU",
                    f"[green]{gpu_name}[/green]",
                )
            else:
                table.add_row(
                    "NVIDIA GPU",
                    "[yellow]Driver unavailable[/yellow]",
                )

        except subprocess.TimeoutExpired:
            table.add_row(
                "NVIDIA GPU",
                "[red]Timeout[/red]",
            )

    else:
        table.add_row(
            "NVIDIA GPU",
            "[yellow]Not detected[/yellow]",
        )

    # Workspace
    workspace = Path("workspace")

    table.add_row(
        "Workspace",
        "[green]Available[/green]"
        if workspace.exists()
        else "[red]Missing[/red]",
    )

    console.print(table)


# =====================================
# ASK COMMAND
# =====================================

@app.command()
def ask(
    prompt: str = typer.Argument(
        ...,
        help="Ask SAPRI AI anything.",
    )
):
    """Ask SAPRI a single question."""

    try:
        console.print(
            "\n[bold cyan]SAPRI AI is thinking...[/bold cyan]\n"
        )

        assistant = AIAssistant()

        response, conversation_id = assistant.chat(prompt)

        console.print(
            Panel(
                response,
                title="[bold green]SAPRI AI[/bold green]",
                border_style="green",
            )
        )

    except Exception as error:
        console.print(
            f"\n[bold red]AI Error:[/bold red] {error}"
        )

        raise typer.Exit(code=1)


# =====================================
# CHAT COMMAND
# =====================================

@app.command()
def chat(
    resume: bool = typer.Option(
        False,
        "--resume",
        help="Resume the latest conversation.",
    ),
    conversation_id: int = typer.Option(
        None,
        "--id",
        help="Open a conversation by ID.",
    ),
):
    """Start SAPRI interactive chat."""

    show_startup_animation()

    if resume and conversation_id is not None:
        console.print(
            "[red]Use either --resume or --id, not both.[/red]"
        )
        raise typer.Exit(code=1)

    selected_conversation_id = None

    # Resume latest conversation
    if resume:
        latest = get_latest_conversation()

        if latest:
            selected_conversation_id = latest["id"]
        else:
            console.print(
                "[yellow]No previous conversation found. "
                "Starting a new chat.[/yellow]"
            )

    # Open conversation by ID
    elif conversation_id is not None:
        selected = get_conversation(conversation_id)

        if not selected:
            console.print(
                f"[red]Conversation #{conversation_id} not found.[/red]"
            )
            raise typer.Exit(code=1)

        selected_conversation_id = selected["id"]

    # Display session information
    if selected_conversation_id is not None:
        selected = get_conversation(selected_conversation_id)

        console.print(
            Panel(
                f"[bold green]Conversation #{selected['id']}[/bold green]\n"
                f"Title: {selected['title']}",
                border_style="green",
            )
        )

    else:
        console.print(
            Panel(
                "[bold cyan]Welcome to SAPRI Interactive Chat[/bold cyan]\n"
                "Type [bold yellow]/paste[/bold yellow] to attach a clipboard screenshot.\n"
                "Type [bold yellow]/exit[/bold yellow] to leave.",
                border_style="cyan",
            )
        )

    try:
        assistant = AIAssistant()
        terminal = TerminalInput()

        while True:
            user_input = terminal.get_input("You")

            # Exit chat
            if user_input.strip().lower() == "/exit":
                console.print(
                    "\n[bold yellow]Chat session ended.[/bold yellow]"
                )
                break

            if not user_input.strip():
                continue

            # Prepare attachment or handle clipboard command
            attachment = None
            normalized_input = user_input.strip().lower()

            # Capture an image copied to the Windows clipboard
            if normalized_input == "/paste":
                try:
                    console.print(
                        "\n[cyan]Capturing image from clipboard...[/cyan]"
                    )

                    clipboard_result = capture_clipboard_image()
                    image_path = clipboard_result["path"]

                    attachment = prepare_image(image_path)
                    prompt = (
                        "Tolong analisis gambar yang saya lampirkan. "
                        "Jelaskan isi gambar, teks yang terlihat, dan "
                        "informasi penting di dalamnya."
                    )

                    console.print(
                        f"[green]Image attached: "
                        f"{clipboard_result['filename']}[/green]"
                    )
                    console.print(
                        "[green]Image prepared successfully![/green]"
                    )

                except Exception as error:
                    console.print(
                        f"\n[bold red]Clipboard Error:[/bold red] {error}"
                    )
                    continue

            else:
                # Detect a PDF or image path entered / dragged into terminal
                attachment_info = detect_attachment(user_input)

                if attachment_info:
                    file_path = attachment_info["path"]

                    console.print(
                        f"\n[cyan]File detected: "
                        f"{attachment_info['filename']}[/cyan]"
                    )

                    try:
                        if attachment_info["file_type"] == "pdf":
                            attachment = prepare_pdf(file_path)
                        else:
                            attachment = prepare_image(file_path)

                        prompt = (
                            "Tolong analisis dokumen atau gambar "
                            f"yang saya lampirkan: "
                            f"{attachment_info['filename']}"
                        )

                        console.print(
                            "[green]Attachment prepared successfully![/green]"
                        )

                    except Exception as error:
                        console.print(
                            f"\n[bold red]Attachment Error:[/bold red] {error}"
                        )
                        continue

                else:
                    prompt = user_input

            # Send input to SAPRI AI
            try:
                console.print(
                    "\n[bold cyan]SAPRI is thinking...[/bold cyan]\n"
                )

                response, selected_conversation_id = assistant.chat(
                    prompt,
                    conversation_id=selected_conversation_id,
                    attachment=attachment,
                )

                console.print(
                    Panel(
                        response,
                        title="[bold green]SAPRI[/bold green]",
                        border_style="green",
                    )
                )

            except Exception as error:
                console.print(
                    f"\n[bold red]AI Error:[/bold red] {error}"
                )

    except Exception as error:
        console.print(
            f"\n[bold red]Chat Error:[/bold red] {error}"
        )

        raise typer.Exit(code=1)


# =====================================
# HISTORY COMMAND
# =====================================

@app.command()
def history():
    """Display saved SAPRI conversations."""

    conversations = list_conversations()

    if not conversations:
        console.print(
            "[yellow]No conversations found.[/yellow]"
        )
        return

    table = Table(title="SAPRI CONVERSATION HISTORY")

    table.add_column("ID", style="cyan")
    table.add_column("Title", style="green")
    table.add_column("Created At")

    for conversation in conversations:
        table.add_row(
            str(conversation["id"]),
            conversation["title"],
            conversation["created_at"],
        )

    console.print(table)


# =====================================
# RENAME COMMAND
# =====================================

@app.command()
def rename(
    conversation_id: int = typer.Argument(
        ...,
        help="Conversation ID",
    ),
    new_title: str = typer.Argument(
        ...,
        help="New conversation title",
    ),
):
    """Rename a saved conversation."""

    try:
        success = rename_conversation(
            conversation_id,
            new_title,
        )

        if success:
            console.print(
                f"[green]Conversation #{conversation_id} "
                f"renamed to '{new_title}'.[/green]"
            )
        else:
            console.print(
                f"[red]Conversation #{conversation_id} not found.[/red]"
            )

    except ValueError as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1)


# =====================================
# DELETE COMMAND
# =====================================

@app.command()
def delete(
    conversation_id: int = typer.Argument(
        ...,
        help="Conversation ID",
    ),
    confirm: bool = typer.Option(
        False,
        "--yes",
        "-y",
        help="Skip confirmation.",
    ),
):
    """Delete a saved conversation."""

    conversation = get_conversation(conversation_id)

    if not conversation:
        console.print(
            f"[red]Conversation #{conversation_id} not found.[/red]"
        )
        raise typer.Exit(code=1)

    if not confirm:
        confirm = typer.confirm(
            f"Delete '{conversation['title']}' and all its messages?"
        )

    if not confirm:
        console.print("[yellow]Deletion cancelled.[/yellow]")
        return

    success = delete_conversation(conversation_id)

    if success:
        console.print(
            f"[green]Conversation #{conversation_id} "
            "deleted successfully.[/green]"
        )


# =====================================
# SEARCH COMMAND
# =====================================

@app.command()
def search(
    query: str = typer.Argument(
        ...,
        help="Search conversations by title or message content.",
    )
):
    """Search saved SAPRI conversations."""

    results = search_conversations(query)

    if not results:
        console.print(
            f"[yellow]No conversations found for '{query}'.[/yellow]"
        )
        return

    table = Table(
        title=f"SEARCH RESULTS: {query}"
    )

    table.add_column("ID", style="cyan")
    table.add_column("Title", style="green")
    table.add_column("Created At")

    for conversation in results:
        table.add_row(
            str(conversation["id"]),
            conversation["title"],
            conversation["created_at"],
        )

    console.print(table)

    console.print(
        f"\n[green]{len(results)} conversation(s) found.[/green]"
    )


# =====================================
# SHOW COMMAND
# =====================================

@app.command()
def show(
    conversation_id: int = typer.Argument(
        ...,
        help="Conversation ID to display.",
    )
):
    """Display all messages from a conversation."""

    conversation = get_conversation(conversation_id)

    if not conversation:
        console.print(
            f"[red]Conversation #{conversation_id} not found.[/red]"
        )
        raise typer.Exit(code=1)

    messages = get_messages(conversation_id)

    console.print(
        Panel(
            f"[bold cyan]CONVERSATION #{conversation_id}[/bold cyan]\n"
            f"Title: {conversation['title']}\n"
            f"Created: {conversation['created_at']}",
            border_style="cyan",
        )
    )

    if not messages:
        console.print(
            "[yellow]This conversation has no messages yet.[/yellow]"
        )
        return

    for message in messages:
        if message["role"] == "user":
            console.print(
                Panel(
                    message["content"],
                    title="[bold cyan]USER[/bold cyan]",
                    border_style="cyan",
                )
            )

        elif message["role"] == "assistant":
            console.print(
                Panel(
                    message["content"],
                    title="[bold green]SAPRI[/bold green]",
                    border_style="green",
                )
            )


# =====================================
# DOCUMENT ATTACH COMMAND
# =====================================

@app.command()
def attach(
    file_path: str = typer.Argument(
        None,
        help="Path to a PDF or image file.",
    ),
    clipboard: bool = typer.Option(
        False,
        "--clipboard",
        help="Attach an image directly from Windows clipboard.",
    ),
):
    """Prepare a PDF or image attachment."""

    try:
        if clipboard:
            console.print(
                "\n[cyan]Capturing image from clipboard...[/cyan]"
            )

            result = capture_clipboard_image()

        else:
            if not file_path:
                console.print(
                    Panel(
                        "[bold cyan]SAPRI DOCUMENT INTELLIGENCE[/bold cyan]\n"
                        "Drag and drop your PDF or image into the terminal.",
                        border_style="cyan",
                    )
                )

                file_path = typer.prompt("File path")

            file_path = file_path.strip().strip('"').strip("'")

            console.print(
                "\n[cyan]Validating file...[/cyan]"
            )

            file_extension = Path(file_path).suffix.lower()

            if file_extension == ".pdf":
                result = prepare_pdf(file_path)

            elif file_extension in [".jpg", ".jpeg", ".png", ".webp"]:
                result = prepare_image(file_path)

            else:
                raise ValueError(
                    f"Unsupported file format: {file_extension}"
                )

        table = Table(title="ATTACHED FILE")

        table.add_column("Property", style="cyan")
        table.add_column("Value", style="green")

        table.add_row("Filename", result["filename"])
        table.add_row("File Type", result["file_type"])
        table.add_row("MIME Type", result["mime_type"])
        table.add_row("Size", f"{result['size_mb']} MB")
        table.add_row("Status", "Prepared successfully")

        console.print(table)

        console.print(
            "\n[bold green]File successfully prepared for SAPRI AI![/bold green]"
        )

    except Exception as error:
        console.print(
            f"\n[bold red]Attachment Error:[/bold red] {error}"
        )
        raise typer.Exit(code=1)


# =====================================
# APPLICATION ENTRY POINT
# =====================================

if __name__ == "__main__":
    app()
