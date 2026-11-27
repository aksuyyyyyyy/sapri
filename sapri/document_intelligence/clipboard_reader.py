
from datetime import datetime
from pathlib import Path

from PIL import ImageGrab


ROOT_DIR = Path(__file__).resolve().parents[2]

IMAGE_OUTPUT_DIR = (
    ROOT_DIR / "workspace" / "documents" / "images"
)


def capture_clipboard_image() -> dict:
    """
    Capture an image from Windows clipboard
    and save it to SAPRI workspace.
    """

    clipboard_data = ImageGrab.grabclipboard()

    if clipboard_data is None:
        raise ValueError(
            "No image found in clipboard. "
            "Take a screenshot first using Win + Shift + S."
        )

    if not hasattr(clipboard_data, "save"):
        raise ValueError(
            "Clipboard does not contain an image. "
            "Please copy a screenshot first."
        )

    IMAGE_OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    filename = f"sapri_screenshot_{timestamp}.png"
    output_path = IMAGE_OUTPUT_DIR / filename

    clipboard_data.save(output_path, format="PNG")

    return {
        "filename": filename,
        "path": str(output_path),
        "file_type": "image",
        "mime_type": "image/png",
        "size_mb": round(
            output_path.stat().st_size / (1024 * 1024),
            2
        ),
        "valid": True,
    }
