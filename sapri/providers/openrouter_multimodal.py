
import httpx

from sapri.core.config import (
    OPENROUTER_API_KEY,
    OPENROUTER_VISION_MODEL,
)


class OpenRouterMultimodalProvider:
    """
    SAPRI provider for image and PDF understanding.
    """

    API_URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(self):
        if not OPENROUTER_API_KEY:
            raise ValueError("OpenRouter API key is missing.")

        if not OPENROUTER_VISION_MODEL:
            raise ValueError("Vision model is missing.")

        self.api_key = OPENROUTER_API_KEY
        self.model = OPENROUTER_VISION_MODEL

    def _send_request(self, messages, plugins=None):
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "temperature": 0.3,
            "max_tokens": 3000,
        }

        if plugins:
            payload["plugins"] = plugins

        response = httpx.post(
            self.API_URL,
            headers=headers,
            json=payload,
            timeout=120,
        )

        if response.is_error:
            raise RuntimeError(
                f"OpenRouter API Error ({response.status_code}): "
                f"{response.text}"
            )

        data = response.json()

        try:
            answer = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise RuntimeError(
                f"Unexpected OpenRouter response: {data}"
            )

        if not answer:
            raise RuntimeError("OpenRouter returned an empty response.")

        return answer

    def analyze_image(self, image_data: dict, prompt: str) -> str:
        if image_data["file_type"] != "image":
            raise ValueError("Input must be an image.")

        data_url = (
            f"{image_data['mime_type']};base64,"
            f"{image_data['data_base64']}"
        )

        data_url = (
            f"data:{data_url}"
        )

        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt,
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": data_url,
                            "detail": "auto",
                        },
                    },
                ],
            }
        ]

        return self._send_request(messages)

    def analyze_pdf(self, pdf_data: dict, prompt: str) -> str:
        if pdf_data["file_type"] != "pdf":
            raise ValueError("Input must be a PDF.")

        data_url = (
            "data:application/pdf;base64,"
            f"{pdf_data['data_base64']}"
        )

        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt,
                    },
                    {
                        "type": "file",
                        "file": {
                            "filename": pdf_data["filename"],
                            "file_data": data_url,
                        },
                    },
                ],
            }
        ]

        # Cloudflare PDF parser is selected explicitly
        # to avoid unintentionally using a paid OCR parser.
        plugins = [
            {
                "id": "file-parser",
                "pdf": {
                    "engine": "cloudflare-ai",
                },
            }
        ]

        return self._send_request(
            messages,
            plugins=plugins,
        )
