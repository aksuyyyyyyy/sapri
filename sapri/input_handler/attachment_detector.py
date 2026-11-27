
import re
from pathlib import Path

SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
}


def detect_attachment(user_input: str):
    """
    Mendeteksi apakah input pengguna merupakan path file
    PDF atau gambar yang didukung SAPRI.
    """

    if not user_input or not user_input.strip():
        return None

    cleaned_input = user_input.strip().strip('"').strip("'")

    # Hilangkan karakter escape yang kadang muncul saat drag and drop.
    cleaned_input = cleaned_input.strip()

    file_path = Path(cleaned_input)

    if not file_path.exists() or not file_path.is_file():
        return None

    if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        return None

    return {
        "path": str(file_path.resolve()),
        "filename": file_path.name,
        "extension": file_path.suffix.lower(),
        "file_type": (
            "pdf" if file_path.suffix.lower() == ".pdf"
            else "image"
        ),
    }
