
from importlib.resources import path
from pathlib import Path


MAX_FILE_SIZE_MB = 20
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


SUPPORTED_FILES = {
    ".pdf": "pdf",
    ".jpg": "image",
    ".jpeg": "image",
    ".png": "image",
    ".webp": "image",
}


def detect_file_type(file_path: Path) -> str:
    """
    Detect file type using its actual file signature.
    """

    with file_path.open("rb") as file:
        header = file.read(16)

    suffix = file_path.suffix.lower()

    if suffix == ".pdf":
        if header.startswith(b"%PDF-"):
            return "pdf"

    elif suffix in [".jpg", ".jpeg"]:
        if header.startswith(b"\xff\xd8\xff"):
            return "image"

    elif suffix == ".png":
        if header.startswith(b"\x89PNG\r\n\x1a\n"):
            return "image"

    elif suffix == ".webp":
        if (
            header.startswith(b"RIFF")
            and header[8:12] == b"WEBP"
        ):
            return "image"

    raise ValueError(
        "File content does not match its extension."
    )


def validate_file(file_path: str) -> dict:
    """
    Validate a PDF or image before cloud processing.
    """

    path = Path(file_path).expanduser().resolve()

    # Check file existence
    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {path}"
        )

    # Check whether path is a file
    if not path.is_file():
        raise ValueError(
            "The provided path is not a file."
        )

    # Check supported extension
    suffix = path.suffix.lower()

    if suffix not in SUPPORTED_FILES:
        raise ValueError(
            f"Unsupported file format: {suffix}"
        )

    # Check file size
    file_size = path.stat().st_size

    if file_size == 0:
        raise ValueError("File is empty.")

    if file_size > MAX_FILE_SIZE_BYTES:
        raise ValueError(
            f"File exceeds the {MAX_FILE_SIZE_MB} MB limit."
        )

    # Verify actual file content
    file_type = detect_file_type(path)

    return {
        "filename": path.name,
        "path": str(path),
        "extension": suffix,
        "file_type": file_type,
        "size_bytes": file_size,
        "size_mb": round(
            file_size / (1024 * 1024),
            2
        ),
        "valid": True,
    }
