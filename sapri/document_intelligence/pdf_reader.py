
import base64
from pathlib import Path

from sapri.document_intelligence.file_validator import (
    validate_file,
)


def prepare_pdf(file_path: str) -> dict:
    """
    Prepare a validated PDF for cloud AI processing.
    """

    file_info = validate_file(file_path)

    if file_info["file_type"] != "pdf":
        raise ValueError("The provided file is not a PDF.")

    path = Path(file_info["path"])

    with path.open("rb") as file:
        pdf_bytes = file.read()

    pdf_base64 = base64.b64encode(
        pdf_bytes
    ).decode("utf-8")

    return {
        "filename": file_info["filename"],
        "file_type": "pdf",
        "mime_type": "application/pdf",
        "size_mb": file_info["size_mb"],
        "data_base64": pdf_base64,
    }
