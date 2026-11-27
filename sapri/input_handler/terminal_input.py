
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
HISTORY_DIR = ROOT_DIR / "workspace"
HISTORY_FILE = HISTORY_DIR / ".sapri_input_history"


class TerminalInput:
    def __init__(self):
        HISTORY_DIR.mkdir(parents=True, exist_ok=True)

        self.session = PromptSession(
            history=FileHistory(str(HISTORY_FILE))
        )

    def get_input(self, prompt="You"):
        """
        Mengambil input pengguna melalui terminal interaktif.
        Riwayat input disimpan secara lokal.
        """
        try:
            return self.session.prompt(f"{prompt} > ").strip()

        except KeyboardInterrupt:
            return ""

        except EOFError:
            return "/exit"
