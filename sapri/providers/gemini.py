
from google import genai

from sapri.providers.base import BaseAIProvider
from sapri.core.prompt import SAPRI_SYSTEM_PROMPT


class GeminiProvider(BaseAIProvider):

    def __init__(self, api_key: str, model: str):

        if not api_key:
            raise ValueError("Gemini API key is missing.")

        self.model = model
        self.client = genai.Client(api_key=api_key)

    def generate(self, prompt: str) -> str:

        response = self.client.models.generate_content(
            model=self.model,
            contents=(
                f"{SAPRI_SYSTEM_PROMPT}\n\n"
                f"User: {prompt}"
            ),
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        return response.text
