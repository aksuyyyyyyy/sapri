
import base64
from pathlib import Path

from sapri.document_intelligence.file_validator import (
    validate_file,
)


MIME_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}


def prepare_image(file_path: str) -> dict:
    """
    Prepare a validated image for cloud AI processing.
    """

    file_info = validate_file(file_path)

    if file_info["file_type"] != "image":
        raise ValueError("The provided file is not an image.")

    path = Path(file_info["path"])

    with path.open("rb") as file:
        image_bytes = file.read()

    image_base64 = base64.b64encode(
        image_bytes
    ).decode("utf-8")

    mime_type = MIME_TYPES[path.suffix.lower()]

    return {
        "filename": file_info["filename"],
        "file_type": "image",
        "mime_type": mime_type,
        "size_mb": file_info["size_mb"],
        "data_base64": image_base64,
    }
