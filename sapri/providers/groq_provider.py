
from groq import Groq

from sapri.providers.base import BaseAIProvider


class GroqProvider(BaseAIProvider):

    def __init__(self, api_key: str, model: str):
        if not api_key:
            raise ValueError("Groq API key is missing.")

        if not model:
            raise ValueError("Groq model ID is missing.")

        self.model = model
        self.client = Groq(api_key=api_key)

    def generate(self, prompt: str) -> str:

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
        )

        return response.choices[0].message.content or ""
