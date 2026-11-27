
import os
from pathlib import Path

from dotenv import load_dotenv


# =====================================
# SAPRI ROOT DIRECTORY
# =====================================

ROOT_DIR = Path(__file__).resolve().parents[2]


# =====================================
# LOAD ENVIRONMENT
# =====================================

ENV_FILE = ROOT_DIR / ".env"

load_dotenv(ENV_FILE)


# =====================================
# APPLICATION CONFIGURATION
# =====================================

APP_NAME = os.getenv("APP_NAME", "SAPRI")

APP_VERSION = os.getenv("APP_VERSION", "0.1.0")

APP_ENV = os.getenv("APP_ENV", "development")


# =====================================
# AI PROVIDER CONFIGURATION
# =====================================

AI_PROVIDER = os.getenv(
    "AI_PROVIDER",
    "openrouter"
).lower()


# =====================================
# OPENROUTER CONFIGURATION
# =====================================

OPENROUTER_API_KEY = os.getenv(
    "OPENROUTER_API_KEY",
    ""
)

OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "openrouter/free"
)
OPENROUTER_VISION_MODEL = os.getenv(
    "OPENROUTER_VISION_MODEL",
    "nvidia/nemotron-3.5-super-vl:free"
)

# =====================================
# CONFIGURATION VALIDATION
# =====================================

def validate_config():

    errors = []

    if AI_PROVIDER != "openrouter":
        errors.append(
            f"Unsupported AI provider: {AI_PROVIDER}"
        )

    if not OPENROUTER_API_KEY:
        errors.append(
            "OpenRouter API key is missing."
        )

    if not OPENROUTER_MODEL:
        errors.append(
            "OpenRouter model is missing."
        )

    if errors:
        raise ValueError("\n".join(errors))

    return True

# =====================================
# CONVERSATION MEMORY CONFIGURATION
# =====================================

MEMORY_WINDOW_SIZE = int(
    os.getenv("MEMORY_WINDOW_SIZE", "20")
)
