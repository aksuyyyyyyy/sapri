
from openrouter import OpenRouter

from sapri.providers.base import BaseAIProvider
from sapri.core.prompt import SAPRI_SYSTEM_PROMPT

from sapri.core.config import (
    OPENROUTER_API_KEY,
    OPENROUTER_MODEL,
)


class OpenRouterProvider(BaseAIProvider):
    """
    SAPRI AI Provider using OpenRouter API.
    """

    def __init__(self):
        if not OPENROUTER_API_KEY:
            raise ValueError("OpenRouter API key is missing.")

        self.api_key = OPENROUTER_API_KEY
        self.model = OPENROUTER_MODEL

    def generate(self, prompt: str, history=None) -> str:

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        messages = [
            {
                "role": "system",
                "content": SAPRI_SYSTEM_PROMPT,
            }
        ]

        if history:
            messages.extend(history)

        messages.append({
            "role": "user",
            "content": prompt,
        })

        try:
            with OpenRouter(api_key=self.api_key) as client:
                response = client.chat.send(
                    model=self.model,
                    messages=messages,
                    stream=False,
                    temperature=0.6,
                    max_tokens=2048,
                )

            # Check response choices
            choices = getattr(response, "choices", None)

            if not choices:
                raise RuntimeError(
                    "OpenRouter tidak mengembalikan pilihan jawaban. "
                    f"Model: {getattr(response, 'model', self.model)}"
                )

            choice = choices[0]
            message = getattr(choice, "message", None)

            if message is None:
                raise RuntimeError(
                    "OpenRouter mengembalikan respons tanpa message."
                )

            answer = getattr(message, "content", None)

            # Handle text content
            if isinstance(answer, list):
                answer = "\n".join(
                    item.get("text", "")
                    if isinstance(item, dict)
                    else getattr(item, "text", "")
                    for item in answer
                )

            if isinstance(answer, str) and answer.strip():
                return answer.strip()

            # Collect diagnostic information
            finish_reason = getattr(
                choice, "finish_reason", "unknown"
            )

            actual_model = getattr(
                response, "model", self.model
            )

            provider = getattr(
                response, "provider", "unknown"
            )

            request_id = getattr(
                response, "id", "unknown"
            )

            refusal = getattr(message, "refusal", None)

            if refusal:
                raise RuntimeError(
                    f"Model menolak permintaan: {refusal}"
                )

            raise RuntimeError(
                "OpenRouter mengembalikan jawaban kosong.\n"
                f"Requested model : {self.model}\n"
                f"Actual model    : {actual_model}\n"
                f"Provider        : {provider}\n"
                f"Finish reason   : {finish_reason}\n"
                f"Request ID      : {request_id}\n"
                "Periksa aktivitas request di dashboard OpenRouter."
            )

        except RuntimeError:
            raise

        except Exception as error:
            raise RuntimeError(
                f"OpenRouter API error: {type(error).__name__}: {error}"
            ) from error
